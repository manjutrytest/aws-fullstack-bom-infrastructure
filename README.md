# AWS Fullstack BOM Infrastructure

A production-ready solution for deploying complete AWS fullstack applications using a Bill of Materials (BOM) CSV file as the source of truth. This extends the backend-only approach to include frontend deployment with CloudFront, S3 static hosting, and CI/CD pipelines.

## 🚀 Quick Start

1. **Prerequisites**: Ensure IAM role `GitHubActionsFullstackBOMRole` exists in AWS account
2. **Update BOM**: Edit `bom/fullstack-bom.csv` to enable/disable resources
3. **Configure Frontend**: Add your React/Vue/Angular app to `frontend/` directory
4. **Deploy**: Run the "Deploy Fullstack BOM Infrastructure" GitHub Actions workflow
5. **Monitor**: Check AWS CloudFormation console and CloudFront distribution

## 📋 Current BOM Status

Based on `bom/fullstack-bom.csv`:

### ✅ Backend Infrastructure
- **VPC**: 10.0.0.0/16 with public/private subnets
- **NAT Gateway**: For private subnet internet access  
- **EC2 Instance**: API server (t3.medium, 40GB)
- **RDS Database**: PostgreSQL database
- **Application Load Balancer**: For API traffic
- **S3 Bucket**: Backend storage

### ✅ Frontend Infrastructure
- **S3 Bucket**: Static website hosting
- **CloudFront Distribution**: Global CDN
- **Route 53**: Custom domain (optional)
- **Certificate Manager**: SSL/TLS certificates
- **CodeBuild**: Frontend build pipeline
- **CodePipeline**: CI/CD automation

## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   CloudFront     │    │   Backend API   │
│   (React/Vue)   │───▶│   Distribution   │───▶│   (EC2/ALB)     │
│   S3 Bucket     │    │   + SSL Cert     │    │   + RDS DB      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   CodePipeline  │    │   Route 53       │    │   VPC Network   │
│   Build & Deploy│    │   DNS (Optional) │    │   Subnets/NAT   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🔧 How It Works

1. **BOM Parser** reads `bom/fullstack-bom.csv` and generates CloudFormation parameters
2. **GitHub Actions** workflow deploys stacks in order: Network → Database → Compute → Frontend → Pipeline
3. **CloudFormation** creates only enabled resources using conditional logic
4. **CodePipeline** automatically builds and deploys frontend on code changes
5. **CloudFront** serves frontend globally with backend API integration

## 📁 Repository Structure

```
├── bom/
│   └── fullstack-bom.csv            # Complete infrastructure definition
├── cloudformation/
│   ├── network-stack.yaml           # VPC, subnets, gateways
│   ├── database-stack.yaml          # RDS, ElastiCache
│   ├── compute-stack.yaml           # EC2, ALB, Auto Scaling
│   ├── frontend-stack.yaml          # S3, CloudFront, Route53
│   └── pipeline-stack.yaml          # CodeBuild, CodePipeline
├── frontend/
│   ├── src/                         # Your React/Vue/Angular app
│   ├── package.json                 # Frontend dependencies
│   ├── buildspec.yml               # CodeBuild configuration
│   └── deploy-config.json          # Deployment settings
├── backend/
│   ├── api/                        # Backend API code (optional)
│   └── scripts/                    # Database migrations, etc.
├── scripts/
│   ├── fullstack-bom-parser.py     # Enhanced BOM parser
│   ├── setup-domain.py             # Domain configuration
│   └── setup-iam-role.ps1          # IAM role setup
├── .github/workflows/
│   ├── deploy-fullstack.yml        # Main deployment workflow
│   └── frontend-only.yml           # Frontend-only updates
└── parameters/                     # Generated CloudFormation parameters
```

## 🎯 Target Environment

- **AWS Account**: Your account ID
- **Region**: eu-north-1 (configurable)
- **Environment**: development/staging/production

## 🌐 Frontend Support

### Supported Frameworks
- ✅ **React** (Create React App, Vite, Next.js static export)
- ✅ **Vue.js** (Vue CLI, Vite, Nuxt.js static)
- ✅ **Angular** (Angular CLI)
- ✅ **Static HTML/CSS/JS**
- ✅ **Gatsby, Hugo, Jekyll** (static site generators)

### Build Configuration
The system automatically detects your frontend framework and configures:
- Build commands (`npm run build`, `yarn build`)
- Output directory (`build/`, `dist/`, `public/`)
- Environment variables
- Cache settings for CloudFront

## 🔄 Deployment Workflows

### Full Stack Deployment
```bash
# Deploy complete infrastructure + applications
.github/workflows/deploy-fullstack.yml
```

### Frontend-Only Updates
```bash
# Update only frontend code (faster)
.github/workflows/frontend-only.yml
```

### Backend-Only Updates
```bash
# Update only backend infrastructure
.github/workflows/backend-only.yml
```

## 🛠️ Configuration Examples

### Basic React + Node.js API
```csv
# Frontend
s3,frontend-bucket,production,frontend-stack,,,,true,eu-north-1,React app hosting
cloudfront,main-distribution,production,frontend-stack,,,,true,eu-north-1,Global CDN
# Backend  
ec2,api-server,production,compute-stack,,t3.medium,40,true,eu-north-1,Node.js API
rds,app-database,production,database-stack,,db.t3.micro,20,true,eu-north-1,PostgreSQL DB
```

### Advanced with Custom Domain
```csv
# Frontend with custom domain
route53,example.com,production,frontend-stack,,,,true,eu-north-1,Custom domain
acm,ssl-cert,production,frontend-stack,,,,true,eu-north-1,SSL certificate
# Load balanced backend
alb,api-loadbalancer,production,compute-stack,,,,true,eu-north-1,Application Load Balancer
```

## 🚀 Getting Started

### 1. Clone and Setup
```bash
git clone <your-repo>
cd aws-fullstack-bom-infrastructure
```

### 2. Add Your Frontend App
```bash
# Copy your existing React/Vue app to frontend/
cp -r /path/to/your/app/* frontend/
```

### 3. Configure BOM
Edit `bom/fullstack-bom.csv` with your requirements

### 4. Deploy IAM Role
```powershell
.\scripts\setup-iam-role.ps1 -Repository "your-org/aws-fullstack-bom-infrastructure"
```

### 5. Run Deployment
Use GitHub Actions workflow "Deploy Fullstack BOM Infrastructure"

## 📊 Monitoring & Observability

- **CloudWatch Dashboards**: Frontend and backend metrics
- **X-Ray Tracing**: End-to-end request tracing
- **CloudFront Analytics**: CDN performance metrics
- **Application Insights**: User experience monitoring

## 💰 Cost Optimization

- **S3 Intelligent Tiering**: Automatic storage optimization
- **CloudFront Caching**: Reduced origin requests
- **Auto Scaling**: Right-sized compute resources
- **Reserved Instances**: Cost savings for predictable workloads

## 🔒 Security Features

- **WAF Integration**: Web application firewall
- **SSL/TLS Everywhere**: End-to-end encryption
- **IAM Least Privilege**: Minimal required permissions
- **VPC Security Groups**: Network-level security
- **Secrets Manager**: Secure credential storage

## 🎯 Next Steps

1. **Custom Domains**: Configure Route 53 and SSL certificates
2. **CI/CD Enhancement**: Add testing and staging environments
3. **Monitoring**: Set up comprehensive observability
4. **Performance**: Optimize CloudFront and caching
5. **Security**: Implement WAF and additional security controls

Ready to deploy your fullstack application with infrastructure as code!