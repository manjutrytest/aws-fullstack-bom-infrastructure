# Getting Started with Fullstack BOM Infrastructure

This guide will help you deploy a complete fullstack application using the BOM (Bill of Materials) driven approach.

## 🎯 What You'll Deploy

- **Frontend**: React TypeScript app with S3 hosting and CloudFront CDN
- **Backend**: EC2 API servers with Application Load Balancer
- **Database**: RDS PostgreSQL with optional ElastiCache Redis
- **CI/CD**: CodeBuild and CodePipeline for automated deployments
- **Security**: WAF, SSL certificates, and VPC networking
- **Monitoring**: CloudWatch dashboards and logging

## 📋 Prerequisites

1. **AWS Account** with administrative access
2. **GitHub Repository** (fork or create new)
3. **AWS CLI** installed and configured
4. **Node.js 18+** for local development
5. **PowerShell** (Windows) or **Bash** (Linux/Mac)

## 🚀 Quick Start (5 minutes)

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone https://github.com/your-org/aws-fullstack-bom-infrastructure.git
cd aws-fullstack-bom-infrastructure

# Install frontend dependencies (optional for local development)
cd frontend
npm install
cd ..
```

### Step 2: Configure BOM File

Edit `bom/fullstack-bom.csv` to enable/disable components:

```csv
# Enable basic fullstack setup
vpc,main-vpc,development,network-stack,10.0.0.0/16,,,true,eu-north-1,Main VPC
ec2,api-server-1,development,compute-stack,,t3.medium,40,true,eu-north-1,API server
rds,app-database,development,database-stack,,db.t3.micro,20,true,eu-north-1,PostgreSQL
s3,frontend-hosting,development,frontend-stack,,,,true,eu-north-1,Frontend hosting
cloudfront,main-distribution,development,frontend-stack,,,,true,eu-north-1,CDN
codebuild,frontend-build,development,pipeline-stack,,,,true,eu-north-1,Build pipeline
```

### Step 3: Deploy IAM Role

```powershell
# Windows PowerShell
.\scripts\setup-iam-role.ps1 -Repository "your-github-username/aws-fullstack-bom-infrastructure"

# Linux/Mac Bash
chmod +x scripts/setup-iam-role.sh
./scripts/setup-iam-role.sh your-github-username/aws-fullstack-bom-infrastructure
```

### Step 4: Configure GitHub Secrets

Add these secrets to your GitHub repository:

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Add **Repository secrets**:
   - `AWS_ACCOUNT_ID`: Your AWS account ID
   - `AWS_ROLE_ARN`: The role ARN from Step 3

### Step 5: Deploy Infrastructure

1. Go to **Actions** tab in GitHub
2. Select **Deploy Fullstack BOM Infrastructure**
3. Click **Run workflow**
4. Fill parameters:
   - **BOM File**: `bom/fullstack-bom.csv`
   - **Environment**: `development`
   - **Dry Run**: `false`

### Step 6: Access Your Application

After deployment completes:
- **Frontend URL**: Check GitHub Actions output or CloudFormation stack outputs
- **API Endpoints**: Available at `/api/*` through CloudFront

## 🏗️ Architecture Deep Dive

### Network Layer
```
VPC (10.0.0.0/16)
├── Public Subnets (1a, 1b)
│   ├── Internet Gateway
│   ├── NAT Gateway
│   └── Application Load Balancer
└── Private Subnets (1a, 1b)
    ├── EC2 API Servers
    └── RDS Database
```

### Frontend Stack
```
User Request
    ↓
Route 53 (Optional Custom Domain)
    ↓
CloudFront Distribution
    ↓
S3 Static Website Hosting
```

### Backend Stack
```
API Request (/api/*)
    ↓
CloudFront → ALB
    ↓
EC2 Instances (Auto Scaling)
    ↓
RDS PostgreSQL + ElastiCache Redis
```

### CI/CD Pipeline
```
GitHub Push
    ↓
CodePipeline Trigger
    ↓
CodeBuild (npm run build)
    ↓
S3 Deployment + CloudFront Invalidation
```

## 🔧 Customization Options

### Frontend Frameworks

The system supports multiple frontend frameworks:

**React (Default)**
```csv
codebuild,frontend-build,development,pipeline-stack,,,,true,eu-north-1,Build,react,npm run build,build
```

**Vue.js**
```csv
codebuild,frontend-build,development,pipeline-stack,,,,true,eu-north-1,Build,vue,npm run build,dist
```

**Angular**
```csv
codebuild,frontend-build,development,pipeline-stack,,,,true,eu-north-1,Build,angular,ng build,dist
```

### Custom Domain Setup

1. **Enable Route53 and ACM in BOM**:
```csv
route53,custom-domain,production,frontend-stack,,,,true,eu-north-1,DNS,yourdomain.com
acm,ssl-certificate,production,frontend-stack,,,,true,eu-north-1,SSL,yourdomain.com
```

2. **Update DNS**: Point your domain's nameservers to Route53

### Environment-Specific Configurations

**Development**
```csv
ec2,api-server-1,development,compute-stack,,t3.micro,20,true,eu-north-1,Dev API
rds,app-database,development,database-stack,,db.t3.micro,20,true,eu-north-1,Dev DB
```

**Production**
```csv
ec2,api-server-1,production,compute-stack,,t3.large,100,true,eu-north-1,Prod API 1
ec2,api-server-2,production,compute-stack,,t3.large,100,true,eu-north-1,Prod API 2
rds,app-database,production,database-stack,,db.t3.small,100,true,eu-north-1,Prod DB
elasticache,redis-cache,production,database-stack,,cache.t3.micro,,true,eu-north-1,Redis
```

## 🔒 Security Best Practices

### Network Security
- ✅ VPC with private subnets for backend
- ✅ Security groups with least privilege
- ✅ NAT Gateway for outbound internet access
- ✅ No direct internet access to databases

### Application Security
- ✅ WAF protection for CloudFront
- ✅ SSL/TLS encryption everywhere
- ✅ Secrets Manager for database credentials
- ✅ IAM roles with minimal permissions

### CI/CD Security
- ✅ OIDC authentication (no access keys)
- ✅ Environment-based approvals
- ✅ Encrypted artifact storage
- ✅ Audit logging via CloudTrail

## 📊 Monitoring and Observability

### CloudWatch Dashboards
- Frontend performance metrics
- Backend API response times
- Database connection health
- CDN cache hit rates

### Logging
- CloudFront access logs
- Application Load Balancer logs
- EC2 application logs
- Database slow query logs

### Alerting
- High error rates
- Database connection failures
- CloudFront 5xx errors
- Auto Scaling events

## 💰 Cost Optimization

### Development Environment
- Use `t3.micro` instances
- Single AZ deployment
- Minimal storage allocation
- Basic monitoring

### Production Environment
- Reserved Instances for predictable workloads
- S3 Intelligent Tiering
- CloudFront caching optimization
- Auto Scaling based on demand

## 🛠️ Troubleshooting

### Common Issues

**1. OIDC Authentication Failed**
```powershell
.\scripts\fix-oidc-trust-policy.ps1
```

**2. Frontend Build Fails**
```bash
# Check buildspec.yml configuration
# Verify package.json scripts
# Check environment variables
```

**3. CloudFront Not Updating**
```bash
# Manual invalidation
aws cloudfront create-invalidation --distribution-id ABCD123 --paths "/*"
```

**4. Database Connection Issues**
```bash
# Check security groups
# Verify VPC configuration
# Check database credentials in Secrets Manager
```

### Getting Help

1. **GitHub Issues**: Report bugs and feature requests
2. **AWS CloudFormation Console**: Check stack events
3. **CloudWatch Logs**: Review application logs
4. **AWS Support**: For AWS-specific issues

## 🚀 Next Steps

1. **Add Backend API**: Implement your API endpoints
2. **Database Migrations**: Set up schema and seed data
3. **Custom Domain**: Configure your domain name
4. **Monitoring**: Set up alerts and dashboards
5. **Testing**: Add automated testing to the pipeline
6. **Scaling**: Configure auto-scaling policies

## 📚 Additional Resources

- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [React Deployment Best Practices](https://create-react-app.dev/docs/deployment/)
- [CloudFormation Best Practices](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/best-practices.html)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

Ready to build your fullstack application! 🎉