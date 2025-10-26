#!/usr/bin/env python3
"""
Mailgun Template Migration Tool

This script allows you to:
1. Download all templates from a Mailgun account (download mode)
2. Upload templates to a Mailgun account (upload mode)

Usage:
    Download templates:
        python mailgun_migration.py download --from-key API_KEY --from-domain DOMAIN
    
    Upload templates:
        python mailgun_migration.py upload --to-key API_KEY --to-domain DOMAIN

Copyright (c) 2025 Bart Verhaegh
Licensed under the MIT License
"""

import argparse
import json
import os
import sys
from typing import Dict, List, Any
import requests
from pathlib import Path


class MailgunMigration:
    """Handles Mailgun template migration operations."""
    
    def __init__(self, api_key: str, domain: str, base_url: str = "https://api.eu.mailgun.net/v3"):
        """
        Initialize the Mailgun client.
        
        Args:
            api_key: Mailgun API key
            domain: Mailgun domain
            base_url: Mailgun API base URL (default: US region)
        """
        self.api_key = api_key
        self.domain = domain
        self.base_url = base_url
        self.auth = ("api", api_key)
        self.templates_dir = Path("templates")
    
    def list_domains(self) -> List[str]:
        """
        List all domains in the Mailgun account.
        
        Returns:
            List of domain names
        """
        url = f"{self.base_url}/domains"
        
        print(f"Fetching domains from Mailgun account...")
        print(f"Using API endpoint: {self.base_url}")
        
        response = requests.get(url, auth=self.auth)
        
        if response.status_code != 200:
            print(f"❌ Error listing domains: {response.status_code}")
            print(f"Response: {response.text}")
            return []
        
        data = response.json()
        domains = [item.get("name") for item in data.get("items", [])]
        
        return domains
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """
        List all templates in the Mailgun account.
        
        Returns:
            List of template metadata
        """
        url = f"{self.base_url}/{self.domain}/templates"
        params = {"limit": 100}  # Max per page
        all_templates = []
        
        print(f"Fetching templates from domain: {self.domain}")
        print(f"Using API endpoint: {self.base_url}")
        
        while True:
            response = requests.get(url, auth=self.auth, params=params)
            
            if response.status_code != 200:
                print(f"\n❌ Error listing templates: {response.status_code}")
                print(f"Response: {response.text}")
                print(f"\n💡 Troubleshooting tips:")
                print(f"   1. Check that your domain '{self.domain}' is correct")
                print(f"   2. Domain should match exactly what's in your Mailgun dashboard")
                print(f"   3. Verify your API key has access to this domain")
                print(f"   4. Ensure you're using the correct region (--from-region us/eu)")
                print(f"   5. Try listing your domains with: curl -u 'api:YOUR_API_KEY' {self.base_url}/domains")
                sys.exit(1)
            
            data = response.json()
            templates = data.get("items", [])
            all_templates.extend(templates)
            
            print(f"  Found {len(templates)} templates in this batch...")
            
            # Check for pagination
            paging = data.get("paging", {})
            next_url = paging.get("next")
            
            if not next_url or not templates:
                break
            
            # For next iteration, we'll use the full URL provided
            url = next_url
            params = {}  # Clear params as they're in the URL
        
        print(f"Total templates found: {len(all_templates)}")
        return all_templates
    
    def get_template(self, template_name: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific template.
        
        Args:
            template_name: Name of the template
            
        Returns:
            Template details including metadata
        """
        url = f"{self.base_url}/{self.domain}/templates/{template_name}"
        
        response = requests.get(url, auth=self.auth)
        
        if response.status_code != 200:
            print(f"Error getting template '{template_name}': {response.status_code}")
            print(f"Response: {response.text}")
            return None
        
        return response.json().get("template", {})
    
    def list_template_versions(self, template_name: str, debug: bool = False) -> List[Dict[str, Any]]:
        """
        List all versions of a specific template.
        
        Args:
            template_name: Name of the template
            debug: If True, print debug information
            
        Returns:
            List of template version metadata
        """
        url = f"{self.base_url}/{self.domain}/templates/{template_name}/versions"
        params = {"limit": 100}
        all_versions = []
        
        if debug:
            print(f"    DEBUG: Calling URL: {url}")
        
        while True:
            response = requests.get(url, auth=self.auth, params=params)
            
            if debug:
                print(f"    DEBUG: Status code: {response.status_code}")
                print(f"    DEBUG: Response body: {response.text[:500]}")  # First 500 chars
            
            if response.status_code != 200:
                print(f"    Error listing versions for '{template_name}': {response.status_code}")
                print(f"    Response: {response.text}")
                return []
            
            data = response.json()
            
            if debug:
                print(f"    DEBUG: Response keys: {list(data.keys())}")
            
            # The versions are nested under 'template' -> 'versions', not 'items'
            template_data = data.get("template", {})
            versions = template_data.get("versions", [])
            
            if debug:
                print(f"    DEBUG: Versions in response: {len(versions)}")
            
            all_versions.extend(versions)
            
            # Check for pagination
            paging = data.get("paging", {})
            next_url = paging.get("next")
            
            if not next_url or not versions:
                break
            
            url = next_url
            params = {}
        
        return all_versions
    
    def get_template_version(self, template_name: str, version_tag: str, debug: bool = False) -> Dict[str, Any]:
        """
        Get a specific version of a template.
        
        Args:
            template_name: Name of the template
            version_tag: Version tag
            debug: If True, print debug information
            
        Returns:
            Template version details
        """
        url = f"{self.base_url}/{self.domain}/templates/{template_name}/versions/{version_tag}"
        
        if debug:
            print(f"      DEBUG: Fetching version from: {url}")
        
        response = requests.get(url, auth=self.auth)
        
        if debug:
            print(f"      DEBUG: Status: {response.status_code}")
            if response.status_code == 200:
                resp_json = response.json()
                template_wrapper = resp_json.get("template", {})
                version_data = template_wrapper.get("version", {})
                print(f"      DEBUG: Version keys: {list(version_data.keys())}")
                if version_data.get("template"):
                    print(f"      DEBUG: Template content length: {len(version_data.get('template'))}")
                if version_data.get("headers"):
                    print(f"      DEBUG: Headers found: {list(version_data.get('headers').keys())}")
        
        if response.status_code != 200:
            print(f"      Error getting template version '{template_name}/{version_tag}': {response.status_code}")
            print(f"      Response: {response.text}")
            return None
        
        # The actual version data is nested under template.version
        template_wrapper = response.json().get("template", {})
        return template_wrapper.get("version", {})
    
    def download_templates(self) -> None:
        """Download all templates and save them as JSON files."""
        # Create templates directory
        self.templates_dir.mkdir(exist_ok=True)
        
        # Get list of all templates
        templates = self.list_templates()
        
        if not templates:
            print("No templates found to download.")
            return
        
        print(f"\nDownloading {len(templates)} templates...")
        
        for template_meta in templates:
            template_name = template_meta.get("name")
            print(f"\n  Processing template: {template_name}")
            
            # Get full template details
            template = self.get_template(template_name)
            
            if not template:
                print(f"    Skipping template '{template_name}' due to error")
                continue
            
            # List all versions for this template
            versions = self.list_template_versions(template_name, debug=False)
            
            template_data = {
                "name": template.get("name"),
                "description": template.get("description", ""),
                "created_at": template.get("createdAt"),
                "versions": []
            }
            
            print(f"    Found {len(versions)} version(s)")
            
            if len(versions) == 0:
                print(f"    ⚠️  WARNING: No versions found for template '{template_name}'")
                print(f"    This template may not have any versions created in Mailgun.")
            
            for version_meta in versions:
                version_tag = version_meta.get("tag")
                print(f"    Processing version: {version_tag}")
                
                # The list endpoint doesn't include template content
                # We need to fetch each version individually to get the full content
                version_detail = self.get_template_version(template_name, version_tag, debug=True)
                
                if not version_detail:
                    print(f"      ⚠️  Failed to fetch version details, skipping")
                    continue
                
                version_info = {
                    "tag": version_detail.get("tag"),
                    "engine": version_detail.get("engine"),
                    "template": version_detail.get("template"),
                    "active": version_meta.get("active", False),
                    "created_at": version_detail.get("createdAt"),
                    "comment": version_detail.get("comment", "")
                }
                
                # Add MJML if present
                if version_detail.get("mjml"):
                    version_info["mjml"] = version_detail.get("mjml")
                
                # Add headers if present (contains Subject, From, Reply-To, etc.)
                if version_detail.get("headers"):
                    version_info["headers"] = version_detail.get("headers")
                
                # Add createdBy if present
                if version_detail.get("createdBy"):
                    version_info["created_by"] = version_detail.get("createdBy")
                
                # Debug: show what we got
                has_content = bool(version_info["template"])
                has_mjml = bool(version_info.get("mjml"))
                has_headers = bool(version_info.get("headers"))
                content_length = len(version_info["template"]) if version_info["template"] else 0
                print(f"      Tag: {version_tag}, Engine: {version_info['engine']}, "
                      f"Template size: {content_length} chars, Has MJML: {has_mjml}, Has headers: {has_headers}")
                
                if has_headers:
                    headers = version_info.get("headers", {})
                    print(f"      Headers: Subject={headers.get('Subject', 'N/A')}, From={headers.get('From', 'N/A')}")
                
                template_data["versions"].append(version_info)
            
            # Save to JSON file
            safe_filename = template_name.replace("/", "_").replace("\\", "_")
            filepath = self.templates_dir / f"{safe_filename}.json"
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(template_data, f, indent=2, ensure_ascii=False)
            
            print(f"    ✓ Saved {len(template_data['versions'])} version(s) to {filepath}")
        
        print(f"\n✓ Successfully downloaded {len(templates)} templates to '{self.templates_dir}' directory")
    
    def create_template(self, name: str, description: str = "") -> bool:
        """
        Create a new template.
        
        Args:
            name: Template name
            description: Template description
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.base_url}/{self.domain}/templates"
        
        data = {
            "name": name,
            "description": description
        }
        
        response = requests.post(url, auth=self.auth, data=data)
        
        if response.status_code not in [200, 201]:
            print(f"    Error creating template: {response.status_code}")
            print(f"    Response: {response.text}")
            return False
        
        return True
    
    def create_template_version(self, template_name: str, version_data: Dict[str, Any]) -> bool:
        """
        Create a new version of a template.
        
        Args:
            template_name: Name of the template
            version_data: Version data including tag, template content, etc.
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.base_url}/{self.domain}/templates/{template_name}/versions"
        
        data = {
            "tag": version_data.get("tag"),
            "template": version_data.get("template"),
            "engine": version_data.get("engine", "handlebars"),
            "active": "yes" if version_data.get("active") else "no",
            "comment": version_data.get("comment", "")
        }
        
        # Add mjml if present
        if version_data.get("mjml"):
            data["mjml"] = version_data.get("mjml")
        
        # Add headers if present (Subject, From, Reply-To, etc.)
        if version_data.get("headers"):
            headers = version_data.get("headers")
            # Headers need to be passed as individual fields
            for key, value in headers.items():
                # Mailgun expects headers like h:X-My-Header for custom headers
                # But Subject, From, Reply-To are direct fields
                if key.lower() in ['subject', 'from', 'reply-to']:
                    data[key.lower()] = value
                else:
                    data[f"h:{key}"] = value
        
        response = requests.post(url, auth=self.auth, data=data)
        
        if response.status_code not in [200, 201]:
            print(f"    Error creating version: {response.status_code}")
            print(f"    Response: {response.text}")
            return False
        
        return True
    
    def upload_templates(self) -> None:
        """Upload all templates from JSON files."""
        if not self.templates_dir.exists():
            print(f"Error: Templates directory '{self.templates_dir}' not found.")
            print("Please run the download command first.")
            sys.exit(1)
        
        # Get all JSON files
        json_files = list(self.templates_dir.glob("*.json"))
        
        if not json_files:
            print(f"No template JSON files found in '{self.templates_dir}' directory.")
            return
        
        print(f"Found {len(json_files)} template files to upload")
        print(f"Uploading to domain: {self.domain}\n")
        
        success_count = 0
        failed_count = 0
        
        for filepath in json_files:
            print(f"Processing: {filepath.name}")
            
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    template_data = json.load(f)
                
                template_name = template_data.get("name")
                description = template_data.get("description", "")
                
                # Create template
                print(f"  Creating template: {template_name}")
                if not self.create_template(template_name, description):
                    print(f"  ✗ Failed to create template '{template_name}'")
                    failed_count += 1
                    continue
                
                # Create versions
                versions = template_data.get("versions", [])
                print(f"  Uploading {len(versions)} version(s)...")
                
                version_success = True
                for version in versions:
                    version_tag = version.get("tag")
                    print(f"    Creating version: {version_tag}")
                    
                    if not self.create_template_version(template_name, version):
                        print(f"    ✗ Failed to create version '{version_tag}'")
                        version_success = False
                        break
                
                if version_success:
                    print(f"  ✓ Successfully uploaded template '{template_name}'")
                    success_count += 1
                else:
                    failed_count += 1
                
            except Exception as e:
                print(f"  ✗ Error processing {filepath.name}: {e}")
                failed_count += 1
            
            print()
        
        print(f"\n{'='*60}")
        print(f"Upload complete!")
        print(f"  Successful: {success_count}")
        print(f"  Failed: {failed_count}")
        print(f"{'='*60}")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Mailgun Template Migration Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  List available domains:
    python mailgun_migration.py list-domains --api-key key-xxx --region eu
  
  Download templates:
    python mailgun_migration.py download --from-key key-xxx --from-domain mg.example.com
  
  Upload templates:
    python mailgun_migration.py upload --to-key key-xxx --to-domain mg.newexample.com
  
  Use EU region:
    python mailgun_migration.py download --from-key key-xxx --from-domain mg.example.com --from-region eu
        """
    )
    
    subparsers = parser.add_subparsers(dest="mode", help="Operation mode", required=True)
    
    # List domains command
    domains_parser = subparsers.add_parser("list-domains", help="List all domains in your Mailgun account")
    domains_parser.add_argument("--api-key", required=True, help="Mailgun API key")
    domains_parser.add_argument("--region", choices=["us", "eu"], default="us",
                                help="Mailgun region (default: us)")
    
    # Download command
    download_parser = subparsers.add_parser("download", help="Download templates from source account")
    download_parser.add_argument("--from-key", required=True, help="Source Mailgun API key")
    download_parser.add_argument("--from-domain", required=True, help="Source Mailgun domain")
    download_parser.add_argument("--from-region", choices=["us", "eu"], default="us",
                                help="Source Mailgun region (default: us)")
    
    # Upload command
    upload_parser = subparsers.add_parser("upload", help="Upload templates to destination account")
    upload_parser.add_argument("--to-key", required=True, help="Destination Mailgun API key")
    upload_parser.add_argument("--to-domain", required=True, help="Destination Mailgun domain")
    upload_parser.add_argument("--to-region", choices=["us", "eu"], default="us",
                                help="Destination Mailgun region (default: us)")
    
    args = parser.parse_args()
    
    # Determine base URL based on region
    def get_base_url(region: str) -> str:
        if region == "eu":
            return "https://api.eu.mailgun.net/v3"
        return "https://api.mailgun.net/v3"
    
    if args.mode == "list-domains":
        base_url = get_base_url(args.region)
        # Use dummy domain since we're just listing domains
        client = MailgunMigration(args.api_key, "dummy", base_url)
        domains = client.list_domains()
        
        if domains:
            print(f"\n✓ Found {len(domains)} domain(s) in your account:\n")
            for i, domain in enumerate(domains, 1):
                print(f"  {i}. {domain}")
            print(f"\nUse one of these domains with --from-domain or --to-domain")
        else:
            print("No domains found or error occurred.")
    
    elif args.mode == "download":
        base_url = get_base_url(args.from_region)
        client = MailgunMigration(args.from_key, args.from_domain, base_url)
        client.download_templates()
    
    elif args.mode == "upload":
        base_url = get_base_url(args.to_region)
        client = MailgunMigration(args.to_key, args.to_domain, base_url)
        client.upload_templates()


if __name__ == "__main__":
    main()

