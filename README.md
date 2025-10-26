# Mailgun Template Migration Tool

A lightweight Python script for migrating Mailgun email templates between accounts.

## Features

- 📥 Download all templates from a Mailgun account to JSON files
- 📤 Upload templates from JSON files to a new Mailgun account
- 🌍 Support for both US and EU regions
- 📝 Preserves all template versions, including MJML
- 🔄 Easy-to-use command-line interface

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Download Templates

Download all templates from your source Mailgun account:

```bash
python mailgun_migration.py download \
  --from-key YOUR_API_KEY \
  --from-domain mg.yourdomain.com
```

For EU region:

```bash
python mailgun_migration.py download \
  --from-key YOUR_API_KEY \
  --from-domain mg.yourdomain.com \
  --from-region eu
```

This will create a `templates/` directory with JSON files for each template.

### Upload Templates

Upload all templates to your destination Mailgun account:

```bash
python mailgun_migration.py upload \
  --to-key YOUR_NEW_API_KEY \
  --to-domain mg.newdomain.com
```

For EU region:

```bash
python mailgun_migration.py upload \
  --to-key YOUR_NEW_API_KEY \
  --to-domain mg.newdomain.com \
  --to-region eu
```

### Complete Migration Example

```bash
# Step 1: Download from old account
python mailgun_migration.py download \
  --from-key key-oldaccount123 \
  --from-domain mg.olddomain.com

# Step 2: Upload to new account
python mailgun_migration.py upload \
  --to-key key-newaccount456 \
  --to-domain mg.newdomain.com
```

## Template Storage

Templates are stored in the `templates/` directory as JSON files. Each file contains:

- Template name and description
- All template versions
- Version details (tag, engine, content, MJML, active status)
- Creation timestamps

## API Key Permissions

Your Mailgun API keys need the following permissions:

- **Download mode**: Read access to templates
- **Upload mode**: Write access to templates

## Regions

Mailgun operates in multiple regions:

- **US** (default): `https://api.mailgun.net/v3`
- **EU**: `https://api.eu.mailgun.net/v3`

Make sure to specify the correct region for your account using `--from-region` or `--to-region`.

## Error Handling

The script provides detailed error messages if:

- API keys are invalid
- Templates cannot be accessed
- Network issues occur
- Template creation fails

## Notes

- The script handles pagination automatically for accounts with many templates
- Template names with special characters are sanitized for file storage
- All template versions are preserved, including their active status
- MJML templates are fully supported

## License

Copyright (c) 2025 Bart Verhaegh

Licensed under the MIT License - feel free to use and modify as needed.

