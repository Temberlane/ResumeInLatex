# LaTeX Resume

This repository contains my resume written in LaTeX.

## Automatic PDF Generation

This repository includes a GitHub Actions workflow that automatically:
- Compiles the LaTeX resume to PDF when `.tex` files are changed
- Uploads the generated PDF to a publicly accessible Google Drive folder (when configured)
- Stores the PDF as a workflow artifact

### Setup

Run ./setup.sh script to get resume templates cloned into the correct spot. Then check .github/GOOGLE_DRIVE_SETUP.md for the Workflow setup.

The workflow runs automatically on:
- Push to main/master branch with changes to `.tex` files
- Pull requests to main/master branch with changes to `.tex` files
- Manual trigger via GitHub Actions tab

### Google Drive Integration

To enable automatic upload to Google Drive:
1. Follow the setup instructions in [`.github/GOOGLE_DRIVE_SETUP.md`](.github/GOOGLE_DRIVE_SETUP.md)
2. Configure the required repository secrets

If Google Drive credentials are not configured, the workflow will still compile the PDF and make it available as a downloadable artifact.

## Local Compilation

To compile the resume locally, you need:
- LaTeX distribution (e.g., TeX Live)
- Required packages: `texlive-latex-base`, `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-fonts-recommended`, `texlive-fonts-extra`

Compile with:
```bash
pdflatex resume.tex
pdflatex resume.tex  # Run twice for proper cross-references
```
