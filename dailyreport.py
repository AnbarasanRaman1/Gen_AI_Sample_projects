import datetime
import os
import time
import pyautogui
import pyperclip
import pyscreeze    

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.8

# Output folder (saves to your current working directory; change if needed)
output_dir = os.getcwd()
today_str = datetime.date.today().strftime("%Y-%m-%d")
now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
excel_path = os.path.join(output_dir, f"daily_report_{today_str}.xlsx")
screenshot_path = os.path.join(output_dir, f"daily_report_{today_str}.png")

print("Bot starting in 3 seconds... Keep hands off mouse and keyboard.")
time.sleep(3)

# 1. Open Chrome and navigate to a clean single-line weather report
pyautogui.press("win")
pyautogui.typewrite("chrome", interval=0.08)
pyautogui.press("enter")
time.sleep(3)

pyautogui.hotkey("ctrl", "l")
# format=3 outputs a compact one-line report, e.g., "Bengaluru: +27°C"
pyautogui.typewrite("https://wttr.in/Bengaluru?format=3", interval=0.05)
pyautogui.press("enter")
time.sleep(4)

# 2. Copy the fetched weather line
pyautogui.hotkey("ctrl", "a")
pyautogui.hotkey("ctrl", "c")
time.sleep(0.8)

fetched_data = pyperclip.paste().strip()
if not fetched_data:
    fetched_data = "Data fetch unavailable"

# Generate a simple comment based on the fetched text
comment = "Good for outdoor activities" if "rain" not in fetched_data.lower() else "Carry an umbrella"

# 3. Open Microsoft Excel via Windows Run dialog
pyautogui.hotkey("win", "r")
pyautogui.typewrite("excel", interval=0.08)
pyautogui.press("enter")
time.sleep(5)  # Wait for Excel splash screen

# Open a Blank Workbook (Enter selects Blank Workbook on Excel's start screen)
pyautogui.press("enter")
time.sleep(2)

# 4. Write header row and data row (Date & Time | Fetched Data | Comment)
headers = ["Date & Time", "Fetched Data", "Comment"]
for col_idx, text in enumerate(headers):
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")
    if col_idx < len(headers) - 1:
        pyautogui.press("tab")

# Move to Row 2, Column A
pyautogui.press("enter")
pyautogui.press("home")
time.sleep(0.5)

row_values = [now_str, fetched_data, comment]
for col_idx, val in enumerate(row_values):
    pyperclip.copy(val)
    pyautogui.hotkey("ctrl", "v")
    if col_idx < len(row_values) - 1:
        pyautogui.press("tab")

pyautogui.press("enter")
time.sleep(1)

# Auto-fit columns (Alt -> H -> O -> I in Windows Excel) so text isn't cut off in screenshot
pyautogui.hotkey("ctrl", "a")
pyautogui.press("alt")
pyautogui.press("h")
pyautogui.press("o")
pyautogui.press("i")
time.sleep(1)

# 5. Save the Excel file with today's date in the filename
pyautogui.press("f12")  # Opens Save As dialog directly in Excel
time.sleep(2)
pyperclip.copy(excel_path)
pyautogui.hotkey("ctrl", "v")
time.sleep(0.5)
pyautogui.press("enter")
time.sleep(2)

# 6. Take a screenshot of the final Excel sheet and save it
screenshot = pyautogui.screenshot()
screenshot.save(screenshot_path)

print(f"Saved Excel report: {excel_path}")
print(f"Saved screenshot:   {screenshot_path}")