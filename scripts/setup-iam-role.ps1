# Setup IAM Role for GitHub Actions Fullstack BOM Deployment
param(
    [Parameter(Mandatory=$true)]
    [string]$Repository,
    
    [Parameter(Mandatory=$false)]
    [string]$RoleName = "GitHubActionsFullstackBOMRole",
    
    [Parameter(Mandatory=$false)]
    [string]$Region = "eu-north-1"
)

Write-Host "🚀 Setting up IAM role for Fullstack BOM deployment" -ForegroundColor Green
Write-Host "Repository: $Repository" -ForegroundColor Yellow
Write-Host "Role Name: $RoleName" -ForegroundColor Yellow
Write-Host "Region: $Region" -ForegroundColor Yellow

# Create IAM role CloudFormation template
$iamTemplate = @"
AWSTemplateFormatVersion: '2010-09-09'
Description: 'IAM role for GitHub Actions Fullstack BOM deployment'

Parameters:
  GitHubRepository:
    Type: String
    Default: '$Repository'
    Description: GitHub repository in format owner/repo
  
  GitHubBranch:
    Type: String
    Default: 'main'
    Description: GitHub branch for OIDC trust
  
  RoleName:
    Type: String
    Default: '$RoleName'
    Description: Name of the IAM role

Resources:
  GitHubOIDCProvider:
    Type: AWS::IAM::OIDCIdentityProvider
    Properties:
      Url: https://token.actions.githubusercontent.com
      ClientIdList:
        - sts.amazonaws.com
      ThumbprintList:
        - 6938fd4d98bab03faadb97b34396831e3780aea1
        - 1c58a3a8518e8759bf075b76b750d4f2df264fcd
      Tags:
        - Key: Purpose
          Value: GitHubActions
        - Key: Repository
          Value: !Ref GitHubRepository

  GitHubActionsRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: !Ref RoleName
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Allow
            Principal:
              Federated: !Ref GitHubOIDCProvider
            Action: sts:AssumeRoleWithWebIdentity
            Condition:
              StringEquals:
                'token.actions.githubusercontent.com:aud': sts.amazonaws.com
              StringLike:
                'token.actions.githubusercontent.com:sub': 
                  - !Sub 'repo:`${GitHubRepository}`:ref:refs/heads/`${GitHubBranch}`'
                  - !Sub 'repo:`${GitHubRepository}`:ref:refs/heads/main'
                  - !Sub 'repo:`${GitHubRepository}`:ref:refs/heads/develop'
                  - !Sub 'repo:`${GitHubRepository}`:environment:development'
                  - !Sub 'repo:`${GitHubRepository}`:environment:staging'
                  - !Sub 'repo:`${GitHubRepository}`:environment:production'
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/PowerUserAccess
      Policies:
        - PolicyName: FullstackBOMDeploymentPolicy
          PolicyDocument:
            Version: '2012-10-17'
            Statement:
              # CloudFormation permissions
              - Effect: Allow
                Action:
                  - cloudformation:*
                Resource: '*'
              
              # IAM permissions for CloudFormation
              - Effect: Allow
                Action:
                  - iam:CreateRole
                  - iam:DeleteRole
                  - iam:UpdateRole
                  - iam:GetRole
                  - iam:PassRole
                  - iam:AttachRolePolicy
                  - iam:DetachRolePolicy
                  - iam:PutRolePolicy
                  - iam:DeleteRolePolicy
                  - iam:GetRolePolicy
                  - iam:ListRolePolicies
                  - iam:ListAttachedRolePolicies
                  - iam:CreateInstanceProfile
                  - iam:DeleteInstanceProfile
                  - iam:AddRoleToInstanceProfile
                  - iam:RemoveRoleFromInstanceProfile
                  - iam:GetInstanceProfile
                  - iam:ListInstanceProfiles
                  - iam:TagRole
                  - iam:UntagRole
                Resource: '*'
              
              # S3 permissions for frontend and artifacts
              - Effect: Allow
                Action:
                  - s3:*
                Resource: '*'
              
              # CloudFront permissions
              - Effect: Allow
                Action:
                  - cloudfront:*
                Resource: '*'
              
              # Route53 permissions
              - Effect: Allow
                Action:
                  - route53:*
                Resource: '*'
              
              # Certificate Manager permissions
              - Effect: Allow
                Action:
                  - acm:*
                Resource: '*'
              
              # CodeBuild and CodePipeline permissions
              - Effect: Allow
                Action:
                  - codebuild:*
                  - codepipeline:*
                  - codestar-connections:*
                Resource: '*'
              
              # WAF permissions
              - Effect: Allow
                Action:
                  - wafv2:*
                Resource: '*'
              
              # CloudWatch Logs permissions
              - Effect: Allow
                Action:
                  - logs:*
                Resource: '*'
              
              # Systems Manager permissions for parameters
              - Effect: Allow
                Action:
                  - ssm:GetParameter
                  - ssm:GetParameters
                  - ssm:PutParameter
                  - ssm:DeleteParameter
                  - ssm:GetParametersByPath
                Resource: '*'
              
              # Secrets Manager permissions
              - Effect: Allow
                Action:
                  - secretsmanager:*
                Resource: '*'
      Tags:
        - Key: Purpose
          Value: GitHubActionsFullstackBOM
        - Key: Repository
          Value: !Ref GitHubRepository
        - Key: CreatedBy
          Value: PowerShellScript

Outputs:
  RoleArn:
    Description: ARN of the created IAM role
    Value: !GetAtt GitHubActionsRole.Arn
    Export:
      Name: !Sub '`${AWS::StackName}-RoleArn'
  
  OIDCProviderArn:
    Description: ARN of the OIDC provider
    Value: !Ref GitHubOIDCProvider
    Export:
      Name: !Sub '`${AWS::StackName}-OIDCProviderArn'
  
  RoleName:
    Description: Name of the created IAM role
    Value: !Ref GitHubActionsRole
    Export:
      Name: !Sub '`${AWS::StackName}-RoleName'
"@

# Write template to file
$templatePath = "iam/setup-fullstack-oidc-role.yaml"
New-Item -ItemType Directory -Force -Path "iam" | Out-Null
$iamTemplate | Out-File -FilePath $templatePath -Encoding UTF8

Write-Host "✅ Created IAM template: $templatePath" -ForegroundColor Green

# Deploy the CloudFormation stack
$stackName = "github-actions-fullstack-oidc-role"

try {
    Write-Host "🚀 Deploying CloudFormation stack: $stackName" -ForegroundColor Yellow
    
    aws cloudformation deploy `
        --template-file $templatePath `
        --stack-name $stackName `
        --parameter-overrides `
            GitHubRepository=$Repository `
            RoleName=$RoleName `
        --capabilities CAPABILITY_NAMED_IAM `
        --region $Region `
        --tags `
            Purpose=GitHubActionsFullstackBOM `
            Repository=$Repository `
            CreatedBy=PowerShellScript
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ IAM role deployed successfully!" -ForegroundColor Green
        
        # Get the role ARN
        $roleArn = aws cloudformation describe-stacks `
            --stack-name $stackName `
            --region $Region `
            --query 'Stacks[0].Outputs[?OutputKey==`RoleArn`].OutputValue' `
            --output text
        
        Write-Host "" -ForegroundColor White
        Write-Host "🎉 Setup Complete!" -ForegroundColor Green
        Write-Host "Role ARN: $roleArn" -ForegroundColor Yellow
        Write-Host "" -ForegroundColor White
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Add this role ARN to your GitHub repository secrets as AWS_ROLE_ARN" -ForegroundColor White
        Write-Host "2. Add your AWS Account ID to GitHub secrets as AWS_ACCOUNT_ID" -ForegroundColor White
        Write-Host "3. Update your BOM file: bom/fullstack-bom.csv" -ForegroundColor White
        Write-Host "4. Run the GitHub Actions workflow: Deploy Fullstack BOM Infrastructure" -ForegroundColor White
        Write-Host "" -ForegroundColor White
        Write-Host "GitHub Secrets to add:" -ForegroundColor Cyan
        Write-Host "AWS_ROLE_ARN = $roleArn" -ForegroundColor Yellow
        Write-Host "AWS_ACCOUNT_ID = $(aws sts get-caller-identity --query Account --output text)" -ForegroundColor Yellow
    }
    else {
        Write-Host "❌ Failed to deploy IAM role" -ForegroundColor Red
        exit 1
    }
}
catch {
    Write-Host "❌ Error deploying CloudFormation stack: $_" -ForegroundColor Red
    exit 1
}

Write-Host "" -ForegroundColor White
Write-Host "🔧 Troubleshooting:" -ForegroundColor Cyan
Write-Host "If you encounter OIDC trust policy issues, run:" -ForegroundColor White
Write-Host ".\scripts\fix-oidc-trust-policy.ps1" -ForegroundColor Yellow