// Module: AI Services RBAC Role Assignment
// Deploys to the resource group containing the AI Services resource

@description('Resource ID of the AI Services account')
param aiServicesResourceId string

@description('Principal ID to assign the role to')
param principalId string

// Parse resource ID to get the account name
var aiServicesName = last(split(aiServicesResourceId, '/'))

// Role definition ID for Cognitive Services OpenAI User
var cognitiveServicesOpenAIUserRoleId = '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'

// Reference existing AI Services resource
resource aiServices 'Microsoft.CognitiveServices/accounts@2024-10-01' existing = {
  name: aiServicesName
}

// RBAC: Cognitive Services OpenAI User
resource roleAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(aiServicesResourceId, principalId, cognitiveServicesOpenAIUserRoleId)
  scope: aiServices
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      cognitiveServicesOpenAIUserRoleId
    )
    principalId: principalId
    principalType: 'ServicePrincipal'
  }
}

output roleAssignmentId string = roleAssignment.id
