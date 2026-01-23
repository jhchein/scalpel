// Bicep infrastructure for Scalpel MCP Tool
// Deploys Azure Function App with Flex Consumption plan
// and Managed Identity for Azure AI Foundry access

@description('Primary location for all resources')
param location string = resourceGroup().location

@description('Unique suffix for resource names')
param resourceSuffix string = uniqueString(resourceGroup().id)

@description('Azure AI Foundry endpoint URL')
param scalpelEndpoint string

@description('API version for Azure AI Foundry')
param scalpelApiVersion string = '2025-04-01-preview'

@description('Maximum document lines (default 2000)')
param scalpelMaxLines int = 2000

// Resource names
var functionAppName = 'func-scalpel-${resourceSuffix}'
var storageName = 'stscalpel${resourceSuffix}'
var appInsightsName = 'appi-scalpel-${resourceSuffix}'
var logAnalyticsName = 'log-scalpel-${resourceSuffix}'

// Storage Account for Function App
resource storageAccount 'Microsoft.Storage/storageAccounts@2025-06-01' = {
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
  }
}

// Log Analytics workspace for Application Insights
resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2025-07-01' = {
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

// Function App (Flex Consumption)
resource functionApp 'Microsoft.Web/sites@2025-03-01' = {
  name: functionAppName
  location: location
  kind: 'functionapp,linux'
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    reserved: true
    siteConfig: {
      linuxFxVersion: 'Python|3.12'
      appSettings: [
        {
          name: 'AzureWebJobsStorage'
          value: 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}'
        }
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: 'python'
        }
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: appInsights.properties.ConnectionString
        }
        {
          name: 'SCALPEL_ENDPOINT'
          value: scalpelEndpoint
        }
        {
          name: 'SCALPEL_API_VERSION'
          value: scalpelApiVersion
        }
        {
          name: 'SCALPEL_MAX_LINES'
          value: string(scalpelMaxLines)
        }
      ]
    }
  }
}

// Role assignment: Cognitive Services OpenAI User
// This grants the Function App's managed identity access to Azure AI Foundry
// Note: This must be applied at the AI Foundry resource level, not here
// The actual role assignment depends on how the AI endpoint is configured

// Outputs
output functionAppName string = functionApp.name
output functionAppHostName string = functionApp.properties.defaultHostName
output managedIdentityPrincipalId string = functionApp.identity.principalId
output storageAccountName string = storageAccount.name
