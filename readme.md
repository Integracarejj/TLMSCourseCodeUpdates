# TLMS Course Code Updates

Automates updating course codes in TalentLMS using Python and Selenium (Edge).

## Prerequisites
- Python 3.11+ installed ([python.org](https://www.python.org/downloads/))
- Microsoft Edge + matching Edge WebDriver ([download](https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/))
- Optional: VS Code editor ([code.visualstudio.com](https://code.visualstudio.com/))

## Setup - this brings the source code into your ide
1. Clone repo:  
   ```powershell
   git clone https://github.com/Integracarejj/TLMSCourseCodeUpdates.git
   cd TLMSCourseCodeUpdates


## Create & activate virtual environment: by doing this it will allow you to import the necessary python libraries

2. python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt


## Update JSON datamapping file: update the list of courses for whichever courses you want to update the course code

3. datamapping.json → "Course Name": "NEWCODE"


## Run code: this is actually kicking off the script.  you'll notice you will need to first hit the login button (SSO) for the script to start.  Once you hit the login you will need to wait for the screen to get to the TLMS courses page.  once there click enter button in your terminal.  this will start the script.

4. python main.py

## Terminal Summary - after kicking off script you will notice it will loop through all courses.  At the end the terminal will print out which courses did not update successfully.  Sometimes courses have a unique character or a mismatch somewhere.  For these courses you can simply update manually through the TalentLMS UI