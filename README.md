# guardian-property-taxes

## src/cache.py
saves each successful lookup so  rerun skips properties it already found

## src/compare.py
normalizes input values and compares to spreadsheet values

## src/load_data.py
drops the blank rows in file

## src/inspect_site.py
this script searches on property and saves what it sees, so the labels can be manually verified

## src/lookup.py
only file that talks to the website, opens the Nueces CAD search page in Chrome, searches for the property, reads the details off the property page, and hands back values

## src/main.py
this file reads the numbers file, searches each proptery ID, compares the results, and writes the output files

# install
python 3 -m venv venv
source venv/bin/activate

pip install numbers-parser
pip install pandas
pip install openpyxl
pip install playwright
pip install rapidfuzz
pip install tenacity

# How to run
## cd ~/guardian-property-taxes-1 
## source venv/bin/activate


