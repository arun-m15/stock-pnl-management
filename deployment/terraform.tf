# Terraform configuration for AWS deployment

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-1"  # Mumbai
}

# RDS PostgreSQL Database
resource "aws_rds_cluster" "traders_db" {
  cluster_identifier      = "traders-companion-db"
  engine                  = "aurora-postgresql"
  engine_version          = "15.2"
  database_name           = "traders_companion"
  master_username         = "traders_user"
  master_password         = random_password.db_password.result
  
  db_subnet_group_name    = aws_db_subnet_group.traders_db.name
  vpc_security_group_ids  = [aws_security_group.traders_db.id]
  
  skip_final_snapshot     = false
  final_snapshot_identifier = "traders-companion-final-snapshot"
  
  backup_retention_period = 7
  preferred_backup_window = "03:00-04:00"
  
  tags = {
    Name = "traders-companion-db"
  }
}

resource "random_password" "db_password" {
  length  = 16
  special = true
}

# RDS Instance
resource "aws_rds_cluster_instance" "traders_db" {
  count              = 2
  cluster_identifier = aws_rds_cluster.traders_db.id
  instance_class     = "db.t3.medium"
  engine              = aws_rds_cluster.traders_db.engine
  engine_version      = aws_rds_cluster.traders_db.engine_version
  publicly_accessible = false

  tags = {
    Name = "traders-companion-db-${count.index + 1}"
  }
}

# ElastiCache Redis
resource "aws_elasticache_cluster" "traders_cache" {
  cluster_id           = "traders-companion-cache"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  engine_version       = "7.0"
  port                 = 6379
  
  security_group_ids   = [aws_security_group.traders_cache.id]
  subnet_group_name    = aws_elasticache_subnet_group.traders.name
  
  tags = {
    Name = "traders-companion-cache"
  }
}

# ECS Cluster for Backend
resource "aws_ecs_cluster" "traders" {
  name = "traders-companion-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }

  tags = {
    Name = "traders-companion"
  }
}

# Task Definition for Backend
resource "aws_ecs_task_definition" "traders_backend" {
  family                   = "traders-backend"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"

  container_definitions = jsonencode([{
    name      = "backend"
    image     = "traders-backend:latest"
    essential = true
    portMappings = [{
      containerPort = 8000
      hostPort      = 8000
      protocol      = "tcp"
    }]
    environment = [
      {
        name  = "DATABASE_URL"
        value = "postgresql://${aws_rds_cluster.traders_db.master_username}:${random_password.db_password.result}@${aws_rds_cluster.traders_db.endpoint}:5432/traders_companion"
      },
      {
        name  = "REDIS_URL"
        value = "redis://${aws_elasticache_cluster.traders_cache.cache_nodes[0].address}:6379"
      }
    ]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = aws_cloudwatch_log_group.traders_backend.name
        awslogs-region        = "ap-south-1"
        awslogs-stream-prefix = "ecs"
      }
    }
  }])

  tags = {
    Name = "traders-backend"
  }
}

# ECS Service for Backend
resource "aws_ecs_service" "traders_backend" {
  name            = "traders-backend-service"
  cluster         = aws_ecs_cluster.traders.id
  task_definition = aws_ecs_task_definition.traders_backend.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.traders[*].id
    security_groups  = [aws_security_group.traders_backend.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.traders_backend.arn
    container_name   = "backend"
    container_port   = 8000
  }

  tags = {
    Name = "traders-backend-service"
  }
}

# ALB for Load Balancing
resource "aws_lb" "traders" {
  name               = "traders-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.traders_alb.id]
  subnets            = aws_subnet.traders[*].id

  enable_deletion_protection = false

  tags = {
    Name = "traders-alb"
  }
}

resource "aws_lb_target_group" "traders_backend" {
  name        = "traders-backend-tg"
  port        = 8000
  protocol    = "HTTP"
  vpc_id      = aws_vpc.traders.id
  target_type = "ip"

  health_check {
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    interval            = 30
    path                = "/api/v1/health"
    matcher             = "200"
  }

  tags = {
    Name = "traders-backend-tg"
  }
}

# ALB Listener
resource "aws_lb_listener" "traders_backend" {
  load_balancer_arn = aws_lb.traders.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.traders_backend.arn
  }
}

# CloudWatch Logs
resource "aws_cloudwatch_log_group" "traders_backend" {
  name              = "/ecs/traders-backend"
  retention_in_days = 7

  tags = {
    Name = "traders-backend-logs"
  }
}

# VPC
resource "aws_vpc" "traders" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "traders-vpc"
  }
}

# Subnets
resource "aws_subnet" "traders" {
  count             = 2
  vpc_id            = aws_vpc.traders.id
  cidr_block        = "10.0.${count.index + 1}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name = "traders-subnet-${count.index + 1}"
  }
}

# Data source for availability zones
data "aws_availability_zones" "available" {
  state = "available"
}

# DB Subnet Group
resource "aws_db_subnet_group" "traders_db" {
  name       = "traders-db-subnet-group"
  subnet_ids = aws_subnet.traders[*].id

  tags = {
    Name = "traders-db-subnet-group"
  }
}

# ElastiCache Subnet Group
resource "aws_elasticache_subnet_group" "traders" {
  name       = "traders-cache-subnet-group"
  subnet_ids = aws_subnet.traders[*].id

  tags = {
    Name = "traders-cache-subnet-group"
  }
}

# Security Groups
resource "aws_security_group" "traders_backend" {
  name   = "traders-backend-sg"
  vpc_id = aws_vpc.traders.id

  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "traders-backend-sg"
  }
}

resource "aws_security_group" "traders_alb" {
  name   = "traders-alb-sg"
  vpc_id = aws_vpc.traders.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "traders-alb-sg"
  }
}

resource "aws_security_group" "traders_db" {
  name   = "traders-db-sg"
  vpc_id = aws_vpc.traders.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.traders_backend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "traders-db-sg"
  }
}

resource "aws_security_group" "traders_cache" {
  name   = "traders-cache-sg"
  vpc_id = aws_vpc.traders.id

  ingress {
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.traders_backend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "traders-cache-sg"
  }
}

# Outputs
output "alb_dns_name" {
  value       = aws_lb.traders.dns_name
  description = "DNS name of the load balancer"
}

output "database_endpoint" {
  value       = aws_rds_cluster.traders_db.endpoint
  description = "RDS cluster endpoint"
}

output "redis_endpoint" {
  value       = aws_elasticache_cluster.traders_cache.cache_nodes[0].address
  description = "Redis endpoint"
}
