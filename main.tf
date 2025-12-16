provider "aws" {
  region = var.aws_region
}

# S3 bucket for storing photos
resource "aws_s3_bucket" "photo_bucket" {
  bucket = var.s3_bucket_name
  acl    = "public-read"

  versioning {
    enabled = true
  }

  tags = {
    Name        = "VividArtPhotoBucket"
    Environment = "dev"
  }
}