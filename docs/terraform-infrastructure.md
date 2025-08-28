# TODO アプリケーション Terraform 構成

## 1. Terraformプロジェクト構成

```
terraform/
├── main.tf              # メインの設定ファイル
├── variables.tf         # 変数定義
├── outputs.tf          # 出力値定義
├── versions.tf         # プロバイダーのバージョン管理
├── environments/       # 環境別設定
│   ├── dev/
│   │   ├── terraform.tfvars
│   │   └── backend.tf
│   ├── staging/
│   │   ├── terraform.tfvars
│   │   └── backend.tf
│   └── prod/
│       ├── terraform.tfvars
│       └── backend.tf
└── modules/            # 再利用可能なモジュール
    ├── dynamodb/
    ├── lambda/
    ├── api-gateway/
    └── s3-cloudfront/
```

## 2. メイン設定ファイル (main.tf)

```hcl
# プロバイダー設定
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# DynamoDB テーブル
resource "aws_dynamodb_table" "todos" {
  name           = "${var.environment}-todos"
  billing_mode   = "ON_DEMAND"
  hash_key       = "id"

  attribute {
    name = "id"
    type = "S"
  }

  attribute {
    name = "created_at"
    type = "S"
  }

  global_secondary_index {
    name     = "created_at-index"
    hash_key = "dummy"
    range_key = "created_at"
    projection_type = "ALL"
  }

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

# Lambda実行ロール
resource "aws_iam_role" "lambda_role" {
  name = "${var.environment}-todo-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

# Lambda実行ポリシー
resource "aws_iam_role_policy" "lambda_policy" {
  name = "${var.environment}-todo-lambda-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:DeleteItem",
          "dynamodb:Scan",
          "dynamodb:Query"
        ]
        Resource = [
          aws_dynamodb_table.todos.arn,
          "${aws_dynamodb_table.todos.arn}/*"
        ]
      }
    ]
  })
}

# Lambda関数用のZIPファイル作成
data "archive_file" "lambda_zip" {
  for_each = toset(var.lambda_functions)
  
  type        = "zip"
  source_dir  = "${path.module}/../lambda/${each.value}"
  output_path = "${path.module}/lambda-${each.value}.zip"
}

# Lambda関数
resource "aws_lambda_function" "todo_functions" {
  for_each = toset(var.lambda_functions)

  filename         = data.archive_file.lambda_zip[each.value].output_path
  function_name    = "${var.environment}-todo-${each.value}"
  role            = aws_iam_role.lambda_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30
  memory_size     = 128

  source_code_hash = data.archive_file.lambda_zip[each.value].output_base64sha256

  environment {
    variables = {
      TABLE_NAME = aws_dynamodb_table.todos.name
      REGION     = var.aws_region
    }
  }

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

# API Gateway
resource "aws_api_gateway_rest_api" "todo_api" {
  name        = "${var.environment}-todo-api"
  description = "TODO Application API"

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

# API Gateway リソース: /todos
resource "aws_api_gateway_resource" "todos" {
  rest_api_id = aws_api_gateway_rest_api.todo_api.id
  parent_id   = aws_api_gateway_rest_api.todo_api.root_resource_id
  path_part   = "todos"
}

# API Gateway リソース: /todos/{id}
resource "aws_api_gateway_resource" "todos_id" {
  rest_api_id = aws_api_gateway_rest_api.todo_api.id
  parent_id   = aws_api_gateway_resource.todos.id
  path_part   = "{id}"
}

# API Gateway メソッド: GET /todos
resource "aws_api_gateway_method" "get_todos" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos.id
  http_method   = "GET"
  authorization = "NONE"
}

# API Gateway メソッド: POST /todos
resource "aws_api_gateway_method" "post_todos" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos.id
  http_method   = "POST"
  authorization = "NONE"
}

# API Gateway メソッド: GET /todos/{id}
resource "aws_api_gateway_method" "get_todo" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos_id.id
  http_method   = "GET"
  authorization = "NONE"
}

# API Gateway メソッド: PUT /todos/{id}
resource "aws_api_gateway_method" "put_todo" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos_id.id
  http_method   = "PUT"
  authorization = "NONE"
}

# API Gateway メソッド: DELETE /todos/{id}
resource "aws_api_gateway_method" "delete_todo" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos_id.id
  http_method   = "DELETE"
  authorization = "NONE"
}

# Lambda統合設定（各メソッド用）
resource "aws_api_gateway_integration" "lambda_integrations" {
  for_each = local.api_lambda_mapping

  rest_api_id = aws_api_gateway_rest_api.todo_api.id
  resource_id = each.value.resource_id
  http_method = each.value.method

  integration_http_method = "POST"
  type                   = "AWS_PROXY"
  uri                    = aws_lambda_function.todo_functions[each.value.lambda_name].invoke_arn
}

# Lambda実行権限
resource "aws_lambda_permission" "api_gateway" {
  for_each = toset(var.lambda_functions)

  statement_id  = "AllowExecutionFromAPIGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.todo_functions[each.value].function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.todo_api.execution_arn}/*/*"
}

# CORS設定
resource "aws_api_gateway_method" "cors_options_todos" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos.id
  http_method   = "OPTIONS"
  authorization = "NONE"
}

resource "aws_api_gateway_method" "cors_options_todos_id" {
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  resource_id   = aws_api_gateway_resource.todos_id.id
  http_method   = "OPTIONS"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "cors_integration_todos" {
  rest_api_id = aws_api_gateway_rest_api.todo_api.id
  resource_id = aws_api_gateway_resource.todos.id
  http_method = aws_api_gateway_method.cors_options_todos.http_method
  type        = "MOCK"

  request_templates = {
    "application/json" = "{\"statusCode\": 200}"
  }
}

resource "aws_api_gateway_integration" "cors_integration_todos_id" {
  rest_api_id = aws_api_gateway_rest_api.todo_api.id
  resource_id = aws_api_gateway_resource.todos_id.id
  http_method = aws_api_gateway_method.cors_options_todos_id.http_method
  type        = "MOCK"

  request_templates = {
    "application/json" = "{\"statusCode\": 200}"
  }
}

# API Gateway デプロイメント
resource "aws_api_gateway_deployment" "todo_api" {
  depends_on = [
    aws_api_gateway_integration.lambda_integrations,
    aws_api_gateway_integration.cors_integration_todos,
    aws_api_gateway_integration.cors_integration_todos_id
  ]

  rest_api_id = aws_api_gateway_rest_api.todo_api.id

  triggers = {
    redeployment = sha1(jsonencode([
      aws_api_gateway_resource.todos.id,
      aws_api_gateway_resource.todos_id.id,
      aws_api_gateway_method.get_todos.id,
      aws_api_gateway_method.post_todos.id,
      aws_api_gateway_method.get_todo.id,
      aws_api_gateway_method.put_todo.id,
      aws_api_gateway_method.delete_todo.id,
    ]))
  }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_api_gateway_stage" "todo_api" {
  deployment_id = aws_api_gateway_deployment.todo_api.id
  rest_api_id   = aws_api_gateway_rest_api.todo_api.id
  stage_name    = var.environment

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

# S3 バケット (フロントエンド用)
resource "aws_s3_bucket" "frontend" {
  bucket = "${var.environment}-todo-app-frontend-${random_string.bucket_suffix.result}"

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

resource "random_string" "bucket_suffix" {
  length  = 8
  special = false
  upper   = false
}

resource "aws_s3_bucket_website_configuration" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  index_document {
    suffix = "index.html"
  }

  error_document {
    key = "index.html"
  }
}

resource "aws_s3_bucket_public_access_block" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_policy" "frontend" {
  depends_on = [aws_s3_bucket_public_access_block.frontend]
  bucket     = aws_s3_bucket.frontend.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "PublicReadGetObject"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.frontend.arn}/*"
      }
    ]
  })
}

# CloudFront ディストリビューション
resource "aws_cloudfront_distribution" "frontend" {
  origin {
    domain_name = aws_s3_bucket_website_configuration.frontend.website_endpoint
    origin_id   = "S3-${aws_s3_bucket.frontend.bucket}"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "http-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  enabled             = true
  is_ipv6_enabled     = true
  default_root_object = "index.html"

  default_cache_behavior {
    allowed_methods        = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "S3-${aws_s3_bucket.frontend.bucket}"
    compress               = true
    viewer_protocol_policy = "redirect-to-https"

    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }

    min_ttl     = 0
    default_ttl = 3600
    max_ttl     = 86400
  }

  custom_error_response {
    error_code         = 404
    response_code      = 200
    response_page_path = "/index.html"
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }

  tags = {
    Environment = var.environment
    Project     = "todo-app"
  }
}

# ローカル変数
locals {
  api_lambda_mapping = {
    "get_todos" = {
      resource_id  = aws_api_gateway_resource.todos.id
      method       = "GET"
      lambda_name  = "list"
    }
    "post_todos" = {
      resource_id  = aws_api_gateway_resource.todos.id
      method       = "POST"
      lambda_name  = "create"
    }
    "get_todo" = {
      resource_id  = aws_api_gateway_resource.todos_id.id
      method       = "GET"
      lambda_name  = "get"
    }
    "put_todo" = {
      resource_id  = aws_api_gateway_resource.todos_id.id
      method       = "PUT"
      lambda_name  = "update"
    }
    "delete_todo" = {
      resource_id  = aws_api_gateway_resource.todos_id.id
      method       = "DELETE"
      lambda_name  = "delete"
    }
  }
}
```

## 3. 変数定義 (variables.tf)

```hcl
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "ap-northeast-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod."
  }
}

variable "lambda_functions" {
  description = "List of Lambda function names"
  type        = list(string)
  default     = ["list", "create", "get", "update", "delete"]
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "todo-app"
}
```

## 4. 出力値定義 (outputs.tf)

```hcl
output "api_gateway_url" {
  description = "API Gateway endpoint URL"
  value       = "https://${aws_api_gateway_rest_api.todo_api.id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}"
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.todos.name
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend"
  value       = aws_s3_bucket.frontend.bucket
}

output "cloudfront_domain_name" {
  description = "CloudFront domain name"
  value       = aws_cloudfront_distribution.frontend.domain_name
}

output "cloudfront_url" {
  description = "CloudFront URL"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}

output "lambda_function_names" {
  description = "Lambda function names"
  value = {
    for k, v in aws_lambda_function.todo_functions : k => v.function_name
  }
}
```

## 5. 環境別設定例 (environments/dev/terraform.tfvars)

```hcl
environment = "dev"
aws_region  = "ap-northeast-1"
project_name = "todo-app"
```

## 6. バックエンド設定例 (environments/dev/backend.tf)

```hcl
terraform {
  backend "s3" {
    bucket = "todo-app-terraform-state-dev"
    key    = "terraform.tfstate"
    region = "ap-northeast-1"
    
    # オプション: DynamoDBでstate lock
    dynamodb_table = "todo-app-terraform-locks"
    encrypt        = true
  }
}
```

## 7. デプロイ手順

```bash
# 1. Terraformを初期化
cd terraform/environments/dev
terraform init

# 2. 設定を検証
terraform validate

# 3. 実行計画を確認
terraform plan

# 4. インフラを構築
terraform apply

# 5. 出力値を確認
terraform output
```

## 8. CI/CD との統合

```yaml
# .github/workflows/terraform.yml
name: Terraform

on:
  push:
    paths:
      - 'terraform/**'
  pull_request:
    paths:
      - 'terraform/**'

jobs:
  terraform:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        environment: [dev, staging, prod]
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v2
        with:
          terraform_version: 1.5.0
      
      - name: Terraform Init
        working-directory: terraform/environments/${{ matrix.environment }}
        run: terraform init
      
      - name: Terraform Plan
        working-directory: terraform/environments/${{ matrix.environment }}
        run: terraform plan
      
      - name: Terraform Apply
        if: github.ref == 'refs/heads/main'
        working-directory: terraform/environments/${{ matrix.environment }}
        run: terraform apply -auto-approve
```

この設定でTerraformによるインフラ自動化が可能です。