import time
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# -------------------- Load Config and Data --------------------
with open("config.json") as f:
    config = json.load(f)

with open("datamapping.json") as f:
    course_mapping = json.load(f)

# -------------------- Setup Edge WebDriver --------------------
edge_options = EdgeOptions()
edge_options.use_chromium = True
edge_options.add_argument("--start-maximized")

service = EdgeService()
driver = webdriver.Edge(service=service, options=edge_options)

# -------------------- Open TalentLMS --------------------
driver.get(config["base_url"])
input("Please complete SAML login manually, then press Enter to continue...")

# -------------------- Loop through course mapping --------------------
start_time = time.time()
updated_count = 0
success_courses = []
failed_courses = []

total_courses = len(course_mapping)

for idx, (course_name, course_code) in enumerate(course_mapping.items(), start=1):
    try:
        print(f"\n[{idx}] Updating course: '{course_name}' -> '{course_code}'")

        # ----------- Re-locate the top search box each iteration -----------
        search_box = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "react-select-2-input"))
        )

        # Click into search box to ensure React has mounted the input properly
        driver.execute_script("arguments[0].click();", search_box)
        time.sleep(0.5)

        search_box.clear()
        search_box.send_keys(course_name)
        time.sleep(1)  # slight pause to allow input to populate
        search_box.send_keys(Keys.RETURN)

        # 2. Click Course Options (gear icon)
        course_options_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "button[data-testid='course-options-button']"))
        )
        course_options_button.click()
        time.sleep(0.5)  # small pause to ensure flyout fully renders

        # 3. Input new course code (with retry and verification)
        for attempt in range(2):
            try:
                code_input = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "catalog-code"))
                )
                placeholder = code_input.get_attribute("placeholder")
                if placeholder != "Insert code":
                    raise Exception(
                        f"Unexpected field placeholder: '{placeholder}'")
                code_input.clear()
                code_input.send_keys(course_code)
                break
            except Exception as e:
                if attempt == 0:
                    print(f"Retrying to locate 'Code' field: {e}")
                    time.sleep(1)
                else:
                    raise

        # 4. Click Save
        save_button = driver.find_element(
            By.CSS_SELECTOR, "button[data-testid='drawer-save']")
        save_button.click()
        time.sleep(1)

        # 5. Click Back
        back_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "button[data-testid='course-back-button']"))
        )
        back_button.click()
        time.sleep(1)

        # 6. Refresh page to avoid stale element issues
        driver.refresh()
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "react-select-2-input"))
        )
        time.sleep(1)

        updated_count += 1
        success_courses.append(course_name)

        # 7. Print progress and estimated time remaining
        elapsed = time.time() - start_time
        avg_time_per_course = elapsed / updated_count
        remaining_courses = total_courses - updated_count
        est_remaining = remaining_courses * avg_time_per_course
        mins, secs = divmod(int(est_remaining), 60)
        print(
            f"Progress: {updated_count}/{total_courses} updated — Estimated remaining: {mins}m {secs}s")

    except Exception as e:
        print(f"Error updating '{course_name}': {e}")
        failed_courses.append(course_name)
        continue

# -------------------- Summary --------------------
total_time = time.time() - start_time
mins, secs = divmod(int(total_time), 60)
print("\n--- Update Summary ---")
print(f"Total courses attempted: {total_courses}")
print(f"Successfully updated: {len(success_courses)}")
print(f"Failed to update: {len(failed_courses)}")
if failed_courses:
    print("Courses failed to update:")
    for course in failed_courses:
        print(f" - {course}")
print(f"Total elapsed time: {mins}m {secs}s")

input("Press Enter to quit browser...")
driver.quit()
