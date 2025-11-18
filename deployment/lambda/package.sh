#!/bin/bash
# Package Lambda function with dependencies
# This script packages the Lambda function and its dependencies into a zip file
# for deployment to AWS Lambda.

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting Lambda packaging process...${NC}"

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/../.." && pwd )"
LAMBDA_DIR="$PROJECT_ROOT/lambda_deploy_2"
PACKAGE_DIR="$SCRIPT_DIR/package"
ZIP_FILE="$SCRIPT_DIR/lambda_package.zip"

# Clean up previous package
echo -e "${YELLOW}Cleaning up previous package...${NC}"
rm -rf "$PACKAGE_DIR"
rm -f "$ZIP_FILE"
mkdir -p "$PACKAGE_DIR"

# Check if lambda_function.py exists
if [ ! -f "$LAMBDA_DIR/lambda_function.py" ]; then
    echo -e "${RED}Error: lambda_function.py not found in $LAMBDA_DIR${NC}"
    exit 1
fi

# Copy Lambda function
echo -e "${YELLOW}Copying Lambda function...${NC}"
cp "$LAMBDA_DIR/lambda_function.py" "$PACKAGE_DIR/"

# Check if requirements.txt exists in lambda directory
if [ -f "$LAMBDA_DIR/requirements.txt" ]; then
    echo -e "${YELLOW}Installing dependencies from requirements.txt...${NC}"
    pip install -r "$LAMBDA_DIR/requirements.txt" -t "$PACKAGE_DIR" --quiet
else
    echo -e "${YELLOW}No requirements.txt found. Using existing dependencies...${NC}"
    # If dependencies are already in lambda_deploy_2, copy them
    if [ -d "$LAMBDA_DIR" ]; then
        echo -e "${YELLOW}Copying existing dependencies...${NC}"
        # Copy Python packages (excluding lambda_function.py and zip files)
        find "$LAMBDA_DIR" -type d -name "__pycache__" -prune -o \
             -type f -name "*.pyc" -prune -o \
             -type f -name "*.zip" -prune -o \
             -type f -name "lambda_function.py" -prune -o \
             -type f -print | while read file; do
            rel_path="${file#$LAMBDA_DIR/}"
            mkdir -p "$PACKAGE_DIR/$(dirname "$rel_path")"
            cp "$file" "$PACKAGE_DIR/$rel_path"
        done
    fi
fi

# Remove unnecessary files
echo -e "${YELLOW}Cleaning up unnecessary files...${NC}"
find "$PACKAGE_DIR" -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
find "$PACKAGE_DIR" -type f -name "*.pyc" -delete
find "$PACKAGE_DIR" -type f -name "*.pyo" -delete
find "$PACKAGE_DIR" -type d -name "*.dist-info" -exec rm -r {} + 2>/dev/null || true
find "$PACKAGE_DIR" -type d -name "tests" -exec rm -r {} + 2>/dev/null || true
find "$PACKAGE_DIR" -type d -name "test" -exec rm -r {} + 2>/dev/null || true

# Create zip file
echo -e "${YELLOW}Creating zip package...${NC}"
cd "$PACKAGE_DIR"
zip -r "$ZIP_FILE" . -q -x "*.git*" "*.pyc" "__pycache__/*" "*.dist-info/*" "tests/*" "test/*"

# Get package size
PACKAGE_SIZE=$(du -h "$ZIP_FILE" | cut -f1)
echo -e "${GREEN}Package created successfully!${NC}"
echo -e "${GREEN}Package size: $PACKAGE_SIZE${NC}"
echo -e "${GREEN}Package location: $ZIP_FILE${NC}"

# Check if package is too large (Lambda limit is 250MB unzipped, 50MB zipped for direct upload)
ZIP_SIZE_MB=$(du -m "$ZIP_FILE" | cut -f1)
if [ "$ZIP_SIZE_MB" -gt 50 ]; then
    echo -e "${YELLOW}Warning: Package size ($ZIP_SIZE_MB MB) exceeds 50MB.${NC}"
    echo -e "${YELLOW}You may need to use S3 for deployment or reduce dependencies.${NC}"
fi

echo -e "${GREEN}Packaging complete!${NC}"
echo -e "${YELLOW}To deploy, use:${NC}"
echo -e "  aws lambda update-function-code --function-name YOUR_FUNCTION_NAME --zip-file fileb://$ZIP_FILE"

