// Bicep infrastructure for Scalpel MCP Tool
// Deploys Azure Function App with Flex Consumption plan
// Uses identity-based storage authentication (no connection strings)

@description('Primary location for all resources')
param location string = resourceGroup().location

@description('Unique suffix for resource names')
param resourceSuffix string = uniqueString(resourceGroup().id)

@description('Azure AI Foundry endpoint URL')
param azureAiFoundryEndpoint string

@description('API version for Azure AI Foundry')
param azureAiFoundryApiVersion string = '2025-04-01-preview'

@description('Maximum document lines (default 2000)')
param scalpelMaxLines int = 2000

@description('Resource ID of the Azure AI Services/OpenAI resource for RBAC (optional)')
param aiServicesResourceId string = ''

@description('Resource group name containing the AI Services resource (required if aiServicesResourceId is provided)')
param aiServicesResourceGroup string = ''

// Resource names
var functionAppName = 'func-scalpel-${resourceSuffix}'
var storageName = 'stscalpel${resourceSuffix}'
var appInsightsName = 'appi-scalpel-${resourceSuffix}'
var logAnalyticsName = 'log-scalpel-${resourceSuffix}'

// RBAC Role Definition IDs
var storageBlobDataOwnerRoleId = 'b7e6dc6d-f1e8-4753-8033-0f276bb0955b'
var storageQueueDataContributorRoleId = '974c5e8b-45b9-4653-ba55-5f855dd0fb88'
var storageTableDataContributorRoleId = '0a9a7e1f-b9d0-4cc4-a60d-0319b160aaa3'
var cognitiveServicesOpenAIUserRoleId = '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'

// Storage Account for Function App (identity-based access)
resource storageAccount 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: true // Required for initial setup, can disable later
  }
}

// Blob container for deployments
resource deploymentContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  name: '${storageAccount.name}/default/deployments'
  properties: {
    publicAccess: 'None'
  }
}

// Log Analytics workspace for Application Insights
resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: logAnalyticsName
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}

// Application Insights
resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logAnalytics.id
  }
}

// Flex Consumption hosting plan
resource flexPlan 'Microsoft.Web/serverfarms@2024-04-01' = {
  name: 'plan-scalpel-${resourceSuffix}'
  location: location
  sku: {
    name: 'FC1'
    tier: 'FlexConsumption'
  }
  kind: 'functionapp'
  properties: {
    reserved: true
  }
}

// Function App (Flex Consumption with identity-based storage)
resource functionApp 'Microsoft.Web/sites@2024-04-01' = {
  name: functionAppName
  location: location
  kind: 'functionapp,linux'
  tags: {
    'azd-service-name': 'function'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    serverFarmId: flexPlan.id
    reserved: true
    functionAppConfig: {
      deployment: {
        storage: {
          type: 'blobContainer'
          value: '${storageAccount.properties.primaryEndpoints.blob}deployments'
          authentication: {
            type: 'SystemAssignedIdentity'
          }
        }
      }
      scaleAndConcurrency: {
        maximumInstanceCount: 100
        instanceMemoryMB: 2048
      }
      runtime: {
        name: 'python'
        version: '3.12'
      }
    }
    siteConfig: {
      appSettings: [
        {
          name: 'AzureWebJobsStorage__accountName'
          value: storageAccount.name
        }
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: appInsights.properties.ConnectionString
        }
        {
          name: 'AZURE_AI_FOUNDRY_ENDPOINT'
          value: azureAiFoundryEndpoint
        }
        {
          name: 'AZURE_AI_FOUNDRY_API_VERSION'
          value: azureAiFoundryApiVersion
        }
        {
          name: 'SCALPEL_MAX_LINES'
          value: string(scalpelMaxLines)
        }
      ]
    }
  }
  dependsOn: [
    deploymentContainer
  ]
}

// RBAC: Storage Blob Data Owner (for deployment packages and host blobs)
resource storageBlobDataOwnerRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, functionApp.id, storageBlobDataOwnerRoleId)
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', storageBlobDataOwnerRoleId)
    principalId: functionApp.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

// RBAC: Storage Queue Data Contributor (for host queue operations)
resource storageQueueDataContributorRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, functionApp.id, storageQueueDataContributorRoleId)
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      storageQueueDataContributorRoleId
    )
    principalId: functionApp.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

// RBAC: Storage Table Data Contributor (for lease management)
resource storageTableDataContributorRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, functionApp.id, storageTableDataContributorRoleId)
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      storageTableDataContributorRoleId
    )
    principalId: functionApp.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

// RBAC: Cognitive Services OpenAI User (for AI Foundry access)
// Deployed as a module to the AI Services resource group (cross-RG deployment)
// Only created if aiServicesResourceId and aiServicesResourceGroup are provided
module aiServicesRbac 'modules/aiServicesRbac.bicep' = if (!empty(aiServicesResourceId) && !empty(aiServicesResourceGroup)) {
  name: 'aiServicesRbacDeployment'
  scope: resourceGroup(aiServicesResourceGroup)
  params: {
    aiServicesResourceId: aiServicesResourceId
    principalId: functionApp.identity.principalId
  }
}

// Entra ID authentication for the Function App
// Allows both:
// - System key authentication (for VS Code MCP client)
// - Entra ID / Managed Identity authentication (for Agent Service)
resource functionAppAuthSettings 'Microsoft.Web/sites/config@2024-04-01' = {
  parent: functionApp
  name: 'authsettingsV2'
  properties: {
    globalValidation: {
      requireAuthentication: false // Allow unauthenticated (system key) access
      unauthenticatedClientAction: 'AllowAnonymous'
    }
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        registration: {
          openIdIssuer: 'https://sts.windows.net/${tenant().tenantId}/v2.0'
          clientId: functionApp.identity.principalId
        }
        validation: {
          defaultAuthorizationPolicy: {
            allowedApplications: []
          }
        }
      }
    }
    login: {
      tokenStore: {
        enabled: true
      }
    }
  }
}

// Outputs
output functionAppName string = functionApp.name
output functionAppHostName string = functionApp.properties.defaultHostName
output functionAppMcpEndpoint string = 'https://${functionApp.properties.defaultHostName}/runtime/webhooks/mcp'
output managedIdentityPrincipalId string = functionApp.identity.principalId
output storageAccountName string = storageAccount.name
output aiServicesResourceId string = aiServicesResourceId
