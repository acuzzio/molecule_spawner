#!/bin/bash
# Setup symbolic link for Blender addon development
# This script creates a symlink from Blender's addons directory to your dev directory

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Setting up Blender addon symlink...${NC}"

# Get Windows username
WIN_USER=$(powershell.exe -Command '$env:USERNAME' | tr -d '\r')
echo -e "Detected Windows username: ${GREEN}${WIN_USER}${NC}"

# Get current directory
CURRENT_DIR=$(pwd)
SOURCE_DIR="${CURRENT_DIR}/src/molecule_spawner"
ADDON_NAME="molecule_spawner"

# Check if source directory exists
if [ ! -d "$SOURCE_DIR" ]; then
    echo -e "${RED}Error: Source directory not found: ${SOURCE_DIR}${NC}"
    exit 1
fi

# Blender version (you can modify this if needed)
BLENDER_VERSION="4.5"
BLENDER_ADDONS_WIN="C:\\Users\\${WIN_USER}\\AppData\\Roaming\\Blender Foundation\\Blender\\${BLENDER_VERSION}\\scripts\\addons"
BLENDER_ADDONS_WSL="/mnt/c/Users/${WIN_USER}/AppData/Roaming/Blender Foundation/Blender/${BLENDER_VERSION}/scripts/addons"

echo -e "Blender version: ${GREEN}${BLENDER_VERSION}${NC}"

# Create addons directory if it doesn't exist
echo -e "${YELLOW}Creating addons directory if needed...${NC}"
mkdir -p "$BLENDER_ADDONS_WSL"

# Remove existing symlink if it exists
if [ -L "${BLENDER_ADDONS_WSL}/${ADDON_NAME}" ] || [ -e "${BLENDER_ADDONS_WSL}/${ADDON_NAME}" ]; then
    echo -e "${YELLOW}Removing existing ${ADDON_NAME} link/directory...${NC}"
    powershell.exe -Command "Remove-Item -Path '${BLENDER_ADDONS_WIN}\\${ADDON_NAME}' -Force -Recurse -ErrorAction SilentlyContinue" 2>/dev/null || true
fi

# Create the symbolic link
echo -e "${YELLOW}Creating symbolic link...${NC}"
WSL_PATH=$(wslpath -w "$SOURCE_DIR" | tr -d '\r')

powershell.exe -Command "New-Item -ItemType SymbolicLink -Path '${BLENDER_ADDONS_WIN}\\${ADDON_NAME}' -Target '${WSL_PATH}'" > /dev/null

# Verify the link works
echo -e "${YELLOW}Verifying symbolic link...${NC}"
if powershell.exe -Command "Test-Path '${BLENDER_ADDONS_WIN}\\${ADDON_NAME}\\__init__.py'" | grep -q "True"; then
    echo -e "${GREEN}✓ Symbolic link created successfully!${NC}"
    echo -e "${GREEN}✓ Blender addon is linked to: ${SOURCE_DIR}${NC}"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Open Blender ${BLENDER_VERSION}"
    echo "2. Go to Edit → Preferences → Add-ons"
    echo "3. Search for '${ADDON_NAME}'"
    echo "4. Enable the addon by checking the checkbox"
    echo ""
    echo -e "${GREEN}Any changes you make to files in ${SOURCE_DIR} will be immediately available in Blender!${NC}"
else
    echo -e "${RED}✗ Failed to verify symbolic link${NC}"
    exit 1
fi
