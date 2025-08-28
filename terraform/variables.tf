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