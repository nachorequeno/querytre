# Clean everything and install
rm -rf build/
rm -rf querytre.egg-info/
pip install -r requirements.txt
pip install --no-build-isolation --force-reinstall --no-cache-dir .
