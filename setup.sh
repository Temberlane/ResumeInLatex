#!/bin/bash

# Initialize and update git submodules
git submodule update --init --recursive

# Check if the resume file exists
if [ ! -f "resumes/jakes/resume.tex" ]; then
    echo "Error: resumes/jakes/resume.tex does not exist"
    exit 1
fi

# Copy the resume file to root directory
cp resumes/jakes/resume.tex .
echo "Successfully copied resumes/jakes/resume.tex to root directory"