#!/usr/bin/env python3
"""
Script to upload PDF files to Google Drive with public view-only permissions.
Requires OAuth environment variables (GOOGLE_DRIVE_OAUTH_CLIENT_ID,
GOOGLE_DRIVE_OAUTH_CLIENT_SECRET, GOOGLE_DRIVE_OAUTH_REFRESH_TOKEN) and
GOOGLE_DRIVE_FOLDER_ID.
"""

import os
import sys
import logging
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def _load_oauth_credentials():
    """Load OAuth credentials details from environment variables."""
    client_id = os.environ.get('GOOGLE_DRIVE_OAUTH_CLIENT_ID')
    client_secret = os.environ.get('GOOGLE_DRIVE_OAUTH_CLIENT_SECRET')
    refresh_token = os.environ.get('GOOGLE_DRIVE_OAUTH_REFRESH_TOKEN')
    token_uri = os.environ.get('GOOGLE_DRIVE_OAUTH_TOKEN_URI', 'https://oauth2.googleapis.com/token')

    missing = [
        name for name, value in [
            ('GOOGLE_DRIVE_OAUTH_CLIENT_ID', client_id),
            ('GOOGLE_DRIVE_OAUTH_CLIENT_SECRET', client_secret),
            ('GOOGLE_DRIVE_OAUTH_REFRESH_TOKEN', refresh_token)
        ]
        if not value
    ]

    if missing:
        raise ValueError(
            'Missing required OAuth environment variables: ' + ', '.join(missing)
        )

    return client_id, client_secret, refresh_token, token_uri


def create_drive_service():
    """Create and return a Google Drive API service object using OAuth credentials."""
    try:
        client_id, client_secret, refresh_token, token_uri = _load_oauth_credentials()

        credentials = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri=token_uri,
            client_id=client_id,
            client_secret=client_secret,
            scopes=['https://www.googleapis.com/auth/drive.file']
        )

        request = Request()
        credentials.refresh(request)

        service = build('drive', 'v3', credentials=credentials)
        logger.info("Successfully created Google Drive service")
        return service

    except Exception as e:
        logger.error(f"Failed to create Google Drive service: {e}")
        raise

def upload_file_to_drive(service, file_path, folder_id):
    """Upload a file to Google Drive and make it publicly viewable. Updates existing file if found."""
    try:
        # Get the filename without path
        filename = os.path.basename(file_path)
        logger.info(f"Uploading {filename} to Google Drive...")
        
        # Check if file with same name already exists in the folder
        existing_file_id = None
        try:
            # Search for files with the same name in the specified folder
            query = f"name='{filename}' and '{folder_id}' in parents and trashed=false"
            results = service.files().list(q=query, fields="files(id, name)").execute()
            files = results.get('files', [])
            
            if files:
                existing_file_id = files[0]['id']
                logger.info(f"Found existing file with ID: {existing_file_id}. Will update it.")
            else:
                logger.info("No existing file found. Will create new file.")
                
        except HttpError as search_error:
            logger.warning(f"Error searching for existing file: {search_error}")
            logger.info("Proceeding to create new file.")
        
        # Create media upload object
        media = MediaFileUpload(file_path, resumable=True)
        
        if existing_file_id:
            # Update existing file
            logger.info(f"Updating existing file: {filename}")
            file = service.files().update(
                fileId=existing_file_id,
                media_body=media,
                fields='id,name,webViewLink'
            ).execute()
            logger.info("File updated successfully (new version created)")
        else:
            # Create new file
            logger.info(f"Creating new file: {filename}")
            file_metadata = {
                'name': filename,
                'parents': [folder_id]
            }
            
            file = service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,webViewLink'
            ).execute()
            logger.info("New file created successfully")
        
        file_id = file.get('id')
        file_name = file.get('name')
        web_view_link = file.get('webViewLink')
        
        logger.info(f"File ID: {file_id}")
        logger.info(f"File name: {file_name}")
        
        # Make the file publicly viewable (only if it's a new file or permissions need updating)
        try:
            permission = {
                'type': 'anyone',
                'role': 'reader'
            }
            service.permissions().create(
                fileId=file_id,
                body=permission,
                fields='id'
            ).execute()
            logger.info("File made publicly viewable")
            
        except HttpError as permission_error:
            logger.warning(f"Failed to set public permissions: {permission_error}")
            logger.info("File uploaded but may not be publicly accessible")
        
        logger.info(f"Public view link: {web_view_link}")
        return file_id, web_view_link
        
    except HttpError as error:
        logger.error(f"HTTP error occurred: {error}")
        raise
    except Exception as error:
        logger.error(f"An error occurred: {error}")
        raise

def main():
    """Main function to handle command line arguments and execute upload."""
    if len(sys.argv) != 2:
        logger.error("Usage: python upload_to_drive.py <file_path>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        sys.exit(1)
    
    # Get folder ID from environment variable
    folder_id = os.environ.get('GOOGLE_DRIVE_FOLDER_ID')
    if not folder_id:
        logger.error("GOOGLE_DRIVE_FOLDER_ID environment variable is not set")
        sys.exit(1)
    
    try:
        # Create Google Drive service
        service = create_drive_service()
        
        # Upload file
        file_id, web_view_link = upload_file_to_drive(service, file_path, folder_id)
        
        # Output results for GitHub Actions
        print(f"::notice::File uploaded successfully to Google Drive")
        print(f"::notice::File ID: {file_id}")
        print(f"::notice::Public view link: {web_view_link}")
        
        # Set output for other workflow steps if needed
        with open(os.environ.get('GITHUB_OUTPUT', '/tmp/github_output'), 'a') as f:
            f.write(f"file_id={file_id}\n")
            f.write(f"web_view_link={web_view_link}\n")
        
        logger.info("Upload completed successfully")
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        print(f"::error::Upload failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
