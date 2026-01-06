#!/usr/bin/env python3
"""
Fullstack BOM Parser - Enhanced version for frontend + backend infrastructure
Reads BOM CSV and creates CloudFormation parameters for complete fullstack deployment
"""

import csv
import json
import os
import sys
import hashlib
from datetime import datetime

def read_bom_csv(file_path):
    """Read BOM CSV file and return enabled resources"""
    resources = []
    
    try:
        with open(file_path, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if row.get('enabled', '').lower() == 'true':
                    resources.append(row)
        
        print(f"✅ Found {len(resources)} enabled resources in BOM")
        return resources
    
    except Exception as e:
        print(f"❌ Error reading BOM file: {e}")
        sys.exit(1)

def create_network_parameters(resources, environment):
    """Create network stack parameters"""
    params = []
    
    # Default values
    vpc_cidr = "10.0.0.0/16"
    pub_1a = "10.0.1.0/24"
    pub_1b = "10.0.2.0/24"
    priv_1a = "10.0.10.0/24"
    priv_1b = "10.0.20.0/24"
    create_nat = "false"
    
    # Extract values from BOM
    for resource in resources:
        if resource['resource_type'] == 'vpc':
            vpc_cidr = resource.get('cidr_block', vpc_cidr)
        elif resource['resource_type'] == 'subnet':
            if 'public-subnet-1a' in resource['resource_name']:
                pub_1a = resource.get('cidr_block', pub_1a)
            elif 'public-subnet-1b' in resource['resource_name']:
                pub_1b = resource.get('cidr_block', pub_1b)
            elif 'private-subnet-1a' in resource['resource_name']:
                priv_1a = resource.get('cidr_block', priv_1a)
            elif 'private-subnet-1b' in resource['resource_name']:
                priv_1b = resource.get('cidr_block', priv_1b)
        elif resource['resource_type'] == 'natgw':
            create_nat = "true"
    
    # Build parameters
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "VpcCidr", "ParameterValue": vpc_cidr},
        {"ParameterKey": "PublicSubnet1aCidr", "ParameterValue": pub_1a},
        {"ParameterKey": "PublicSubnet1bCidr", "ParameterValue": pub_1b},
        {"ParameterKey": "PrivateSubnet1aCidr", "ParameterValue": priv_1a},
        {"ParameterKey": "PrivateSubnet1bCidr", "ParameterValue": priv_1b},
        {"ParameterKey": "CreateNatGateway", "ParameterValue": create_nat}
    ]
    
    return params

def create_compute_parameters(resources, environment):
    """Create compute stack parameters with ALB support"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "NetworkStackName", "ParameterValue": "network-stack"},
        {"ParameterKey": "CreateInstance1", "ParameterValue": "false"},
        {"ParameterKey": "CreateInstance2", "ParameterValue": "false"},
        {"ParameterKey": "CreateLoadBalancer", "ParameterValue": "false"},
        {"ParameterKey": "InstanceType1", "ParameterValue": "t3.medium"},
        {"ParameterKey": "InstanceType2", "ParameterValue": "t3.medium"},
        {"ParameterKey": "VolumeSize1", "ParameterValue": "40"},
        {"ParameterKey": "VolumeSize2", "ParameterValue": "40"},
        {"ParameterKey": "KeyPairName", "ParameterValue": ""},
        {"ParameterKey": "DatabaseStackName", "ParameterValue": "database-stack"}
    ]
    
    # Check for EC2 instances and ALB in BOM
    ec2_count = 0
    has_alb = False
    
    for resource in resources:
        if resource['resource_type'] == 'ec2':
            ec2_count += 1
            instance_type = resource.get('instance_type', 't3.medium')
            storage_size = str(resource.get('storage_size', '40'))
            
            if ec2_count == 1:
                params[2]["ParameterValue"] = "true"  # CreateInstance1
                params[5]["ParameterValue"] = instance_type  # InstanceType1
                params[7]["ParameterValue"] = storage_size  # VolumeSize1
            elif ec2_count == 2:
                params[3]["ParameterValue"] = "true"  # CreateInstance2
                params[6]["ParameterValue"] = instance_type  # InstanceType2
                params[8]["ParameterValue"] = storage_size  # VolumeSize2
        
        elif resource['resource_type'] == 'alb':
            has_alb = True
    
    if has_alb:
        params[4]["ParameterValue"] = "true"  # CreateLoadBalancer
    
    return params

def create_database_parameters(resources, environment):
    """Create database stack parameters"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "NetworkStackName", "ParameterValue": "network-stack"},
        {"ParameterKey": "CreateDatabase", "ParameterValue": "false"},
        {"ParameterKey": "CreateCache", "ParameterValue": "false"},
        {"ParameterKey": "DatabaseInstanceType", "ParameterValue": "db.t3.micro"},
        {"ParameterKey": "DatabaseStorage", "ParameterValue": "20"},
        {"ParameterKey": "CacheInstanceType", "ParameterValue": "cache.t3.micro"},
        {"ParameterKey": "DatabaseEngine", "ParameterValue": "postgres"},
        {"ParameterKey": "DatabaseName", "ParameterValue": "appdb"},
        {"ParameterKey": "DatabaseUsername", "ParameterValue": "dbadmin"}
    ]
    
    # Check for database resources in BOM
    for resource in resources:
        if resource['resource_type'] == 'rds':
            params[2]["ParameterValue"] = "true"  # CreateDatabase
            params[4]["ParameterValue"] = resource.get('instance_type', 'db.t3.micro')
            params[5]["ParameterValue"] = str(resource.get('storage_size', '20'))
        elif resource['resource_type'] == 'elasticache':
            params[3]["ParameterValue"] = "true"  # CreateCache
            params[6]["ParameterValue"] = resource.get('instance_type', 'cache.t3.micro')
    
    return params

def create_storage_parameters(resources, environment):
    """Create storage stack parameters"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "CreateBackendBucket", "ParameterValue": "false"},
        {"ParameterKey": "BackendBucketName", "ParameterValue": ""}
    ]
    
    # Check for backend S3 buckets in BOM
    for resource in resources:
        if resource['resource_type'] == 's3' and 'backend' in resource['resource_name']:
            params[1]["ParameterValue"] = "true"  # CreateBackendBucket
            bucket_name = f"bom-backend-storage-{environment}-{datetime.now().strftime('%Y%m%d')}"
            params[2]["ParameterValue"] = bucket_name.lower()
            break
    
    return params

def create_frontend_parameters(resources, environment):
    """Create frontend stack parameters"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "CreateFrontendBucket", "ParameterValue": "false"},
        {"ParameterKey": "CreateCloudFront", "ParameterValue": "false"},
        {"ParameterKey": "CreateCustomDomain", "ParameterValue": "false"},
        {"ParameterKey": "CreateSSLCertificate", "ParameterValue": "false"},
        {"ParameterKey": "FrontendBucketName", "ParameterValue": ""},
        {"ParameterKey": "DomainName", "ParameterValue": ""},
        {"ParameterKey": "ComputeStackName", "ParameterValue": "compute-stack"},
        {"ParameterKey": "Framework", "ParameterValue": "react"}
    ]
    
    # Check for frontend resources in BOM
    domain_name = ""
    framework = "react"
    
    for resource in resources:
        if resource['resource_type'] == 's3' and 'frontend' in resource['resource_name']:
            params[1]["ParameterValue"] = "true"  # CreateFrontendBucket
            bucket_name = f"bom-frontend-{environment}-{datetime.now().strftime('%Y%m%d')}"
            params[5]["ParameterValue"] = bucket_name.lower()
        elif resource['resource_type'] == 'cloudfront':
            params[2]["ParameterValue"] = "true"  # CreateCloudFront
            framework = resource.get('framework', 'react')
            params[8]["ParameterValue"] = framework
        elif resource['resource_type'] == 'route53':
            params[3]["ParameterValue"] = "true"  # CreateCustomDomain
            domain_name = resource.get('domain_name', '')
            params[6]["ParameterValue"] = domain_name
        elif resource['resource_type'] == 'acm':
            params[4]["ParameterValue"] = "true"  # CreateSSLCertificate
            if not domain_name:
                domain_name = resource.get('domain_name', '')
                params[6]["ParameterValue"] = domain_name
    
    return params

def create_pipeline_parameters(resources, environment):
    """Create CI/CD pipeline stack parameters"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "CreateCodeBuild", "ParameterValue": "false"},
        {"ParameterKey": "CreateCodePipeline", "ParameterValue": "false"},
        {"ParameterKey": "FrontendStackName", "ParameterValue": "frontend-stack"},
        {"ParameterKey": "GitHubRepository", "ParameterValue": ""},
        {"ParameterKey": "GitHubBranch", "ParameterValue": "main"},
        {"ParameterKey": "BuildCommand", "ParameterValue": "npm run build"},
        {"ParameterKey": "OutputDirectory", "ParameterValue": "build"},
        {"ParameterKey": "Framework", "ParameterValue": "react"}
    ]
    
    # Check for pipeline resources in BOM
    for resource in resources:
        if resource['resource_type'] == 'codebuild':
            params[1]["ParameterValue"] = "true"  # CreateCodeBuild
            params[6]["ParameterValue"] = resource.get('build_command', 'npm run build')
            params[7]["ParameterValue"] = resource.get('output_dir', 'build')
            params[8]["ParameterValue"] = resource.get('framework', 'react')
        elif resource['resource_type'] == 'codepipeline':
            params[2]["ParameterValue"] = "true"  # CreateCodePipeline
    
    return params

def create_security_parameters(resources, environment):
    """Create security stack parameters"""
    params = [
        {"ParameterKey": "Environment", "ParameterValue": environment},
        {"ParameterKey": "CreateWAF", "ParameterValue": "false"},
        {"ParameterKey": "FrontendStackName", "ParameterValue": "frontend-stack"}
    ]
    
    # Check for security resources in BOM
    for resource in resources:
        if resource['resource_type'] == 'waf':
            params[1]["ParameterValue"] = "true"  # CreateWAF
    
    return params

def generate_buildspec(resources):
    """Generate buildspec.yml for CodeBuild"""
    # Find frontend configuration
    framework = "react"
    build_command = "npm run build"
    output_dir = "build"
    
    for resource in resources:
        if resource['resource_type'] == 'codebuild':
            framework = resource.get('framework', 'react')
            build_command = resource.get('build_command', 'npm run build')
            output_dir = resource.get('output_dir', 'build')
            break
    
    buildspec = {
        "version": "0.2",
        "phases": {
            "install": {
                "runtime-versions": {
                    "nodejs": "18"
                },
                "commands": [
                    "echo Installing dependencies...",
                    "cd frontend",
                    "npm ci"
                ]
            },
            "pre_build": {
                "commands": [
                    "echo Pre-build phase...",
                    "echo Build started on `date`"
                ]
            },
            "build": {
                "commands": [
                    f"echo Building {framework} application...",
                    build_command,
                    "echo Build completed on `date`"
                ]
            },
            "post_build": {
                "commands": [
                    "echo Post-build phase...",
                    "echo Listing build output:",
                    f"ls -la {output_dir}/"
                ]
            }
        },
        "artifacts": {
            "files": [
                "**/*"
            ],
            "base-directory": f"frontend/{output_dir}",
            "name": "frontend-build-$(date +%Y-%m-%d)"
        }
    }
    
    return buildspec

def main():
    if len(sys.argv) != 3:
        print("Usage: python fullstack-bom-parser.py <bom-file> <environment>")
        sys.exit(1)
    
    bom_file = sys.argv[1]
    environment = sys.argv[2]
    
    print(f"🔍 Processing Fullstack BOM file: {bom_file}")
    print(f"🎯 Target environment: {environment}")
    
    # Read BOM
    resources = read_bom_csv(bom_file)
    
    # Create output directory
    os.makedirs('parameters', exist_ok=True)
    os.makedirs('frontend', exist_ok=True)
    
    # Generate parameters for each stack
    stacks = {
        'network-stack': create_network_parameters(resources, environment),
        'database-stack': create_database_parameters(resources, environment),
        'compute-stack': create_compute_parameters(resources, environment),
        'storage-stack': create_storage_parameters(resources, environment),
        'frontend-stack': create_frontend_parameters(resources, environment),
        'pipeline-stack': create_pipeline_parameters(resources, environment),
        'security-stack': create_security_parameters(resources, environment)
    }
    
    # Write parameter files
    for stack_name, params in stacks.items():
        param_file = f'parameters/{stack_name}-parameters.json'
        with open(param_file, 'w') as f:
            json.dump(params, f, indent=2)
        print(f"✅ Created {param_file}")
    
    # Generate buildspec.yml
    buildspec = generate_buildspec(resources)
    with open('frontend/buildspec.yml', 'w') as f:
        import yaml
        yaml.dump(buildspec, f, default_flow_style=False)
    print("✅ Created frontend/buildspec.yml")
    
    # Create deployment manifest
    manifest = {
        "deployment_order": [
            "network-stack", 
            "database-stack", 
            "storage-stack", 
            "compute-stack", 
            "frontend-stack", 
            "pipeline-stack",
            "security-stack"
        ],
        "stacks": {
            "network-stack": {"template": "cloudformation/network-stack.yaml"},
            "database-stack": {"template": "cloudformation/database-stack.yaml"},
            "compute-stack": {"template": "cloudformation/compute-stack.yaml"},
            "storage-stack": {"template": "cloudformation/storage-stack.yaml"},
            "frontend-stack": {"template": "cloudformation/frontend-stack.yaml"},
            "pipeline-stack": {"template": "cloudformation/pipeline-stack.yaml"},
            "security-stack": {"template": "cloudformation/security-stack.yaml"}
        },
        "frontend_config": {
            "framework": next((r.get('framework', 'react') for r in resources if r['resource_type'] == 'cloudfront'), 'react'),
            "build_command": next((r.get('build_command', 'npm run build') for r in resources if r['resource_type'] == 'codebuild'), 'npm run build'),
            "output_directory": next((r.get('output_dir', 'build') for r in resources if r['resource_type'] == 'codebuild'), 'build')
        }
    }
    
    with open('parameters/deployment-manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)
    
    print("✅ Created deployment manifest")
    print("🚀 Ready for fullstack deployment!")
    
    # Print summary
    print("\n📊 Deployment Summary:")
    enabled_stacks = []
    for stack_name, params in stacks.items():
        has_resources = any(p["ParameterValue"] == "true" for p in params if "Create" in p["ParameterKey"])
        if has_resources:
            enabled_stacks.append(stack_name)
    
    print(f"   Enabled stacks: {', '.join(enabled_stacks)}")
    print(f"   Total resources: {len(resources)}")

if __name__ == '__main__':
    main()