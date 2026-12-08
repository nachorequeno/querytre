
#!/bin/bash

set -e

echo "======================================"
echo " Cleaning previous build files"
echo "======================================"

rm -rf build/
rm -rf querytre.egg-info/
rm -rf dist/

echo "======================================"
echo " Installing dependencies"
echo "======================================"

# First try online installation with a timeout.
# If PyPI is unavailable, fall back to local pip cache.

if curl -fsSI --connect-timeout 5 --max-time 10 \
    https://pypi.org/simple/ > /dev/null 2>&1; then

    echo "Internet/PyPI available. Installing dependencies..."

    pip install --retries 1 --timeout 10 -r requirements.txt || {
        echo "Online installation failed. Falling back to local cache..."

        pip install --no-index \
            --find-links ~/.cache/pip \
            -r requirements.txt
    }

else
    echo "PyPI unavailable. Using local pip cache..."

    pip install --no-index \
        --find-links ~/.cache/pip \
        -r requirements.txt
fi

echo "======================================"
echo " Rebuilding and installing project"
echo "======================================"

pip install \
    --no-build-isolation \
    --force-reinstall \
    --no-cache-dir \
    --no-deps \
    .

echo "======================================"
echo " Build completed successfully"
echo "======================================"
