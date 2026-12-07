# Unapplied. This workstation has no Snowflake account and Terraform was not run.
terraform {
  required_version = ">= 1.5"
}
# provider "snowflake" { ... }  # not configured
output "applied" {
  value = false
}
