# Google Drive Upload Setup

This repository ships with a GitHub Actions workflow that compiles the LaTeX resume to PDF and uploads the artifact to a Google Drive folder using OAuth credentials. Follow the steps below to enable the integration.

## 1. Enable the Google Drive API

1. Visit the [Google Cloud Console](https://console.cloud.google.com/).
2. Select an existing project or create a new one.
3. Navigate to **APIs & Services → Library** and enable the **Google Drive API**.

## 2. Configure OAuth client credentials

1. Open **APIs & Services → Credentials**.
2. Click **Create Credentials → OAuth client ID**.
3. Choose **Desktop app** as the application type. (A desktop client works well for non-interactive refresh token flows.)
4. Download the resulting JSON file or copy the **Client ID** and **Client secret**.

> The workflow only requires the client ID, client secret, and a refresh token. The OAuth consent screen must include the `https://www.googleapis.com/auth/drive.file` scope.

## 3. Generate a refresh token

You can generate a refresh token once and store it as a GitHub secret. Two options are provided below:

### Option A: Google OAuth Playground

1. Visit the [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/).
2. Click the gear icon in the top-right corner and check **Use your own OAuth credentials**. Enter the client ID and client secret from step 2.
3. In Step 1, input the scope `https://www.googleapis.com/auth/drive.file` and click **Authorize APIs**. Complete the consent screen.
4. In Step 2, click **Exchange authorization code for tokens**. The page now shows an access token and a refresh token.
5. Copy the refresh token value for use in the GitHub secret.

### Option B: Local helper script

1. Save the downloaded OAuth client JSON to your machine.
2. Run a helper script of your choice (for example, using `google-auth-oauthlib.flow.InstalledAppFlow`) to authorize with the same scope and capture the refresh token.
3. Store the refresh token securely after the flow completes.

## 4. Prepare the destination folder

1. Create a folder in Google Drive where the PDF should be uploaded.
2. Share the folder with anyone who needs edit access, and optionally change the folder sharing settings to **Anyone with the link → Viewer** for public access.
3. Copy the folder ID (the long string after `/folders/` in the URL).

## 5. Configure GitHub secrets

Navigate to **Repository Settings → Secrets and variables → Actions** and add the following secrets:

- `GOOGLE_DRIVE_OAUTH_CLIENT_ID` – OAuth client ID from step 2.
- `GOOGLE_DRIVE_OAUTH_CLIENT_SECRET` – OAuth client secret from step 2.
- `GOOGLE_DRIVE_OAUTH_REFRESH_TOKEN` – Refresh token obtained in step 3.
- `GOOGLE_DRIVE_OAUTH_TOKEN_URI` – (Optional) Override for the token endpoint. Leave empty to use `https://oauth2.googleapis.com/token`.
- `GOOGLE_DRIVE_FOLDER_ID` – The folder ID captured in step 4.

## 6. Run the workflow

Once the secrets are configured, trigger the workflow by pushing changes to the `.tex` files or by using the **Run workflow** button. The workflow output will contain a public link to the uploaded PDF when the upload succeeds.

## Troubleshooting

- **Missing or invalid refresh token** – Ensure the refresh token is copied correctly and that the consent screen lists the Drive scope. Refresh tokens can expire if not used for a long period; repeat step 3 to issue a new one.
- **Insufficient permissions** – Confirm that the OAuth consent grants access to the target Drive folder and that the folder permissions allow the OAuth account to upload files.
- **Upload skipped** – Verify that all secrets are set. The workflow logs explicitly list which values were missing if the upload step is skipped.

For more details, consult the workflow definition at [`.github/workflows/compile-and-upload.yml`](workflows/compile-and-upload.yml) and the upload script at [`scripts/upload_to_drive.py`](scripts/upload_to_drive.py).
