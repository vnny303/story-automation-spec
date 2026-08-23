import google.auth
import gspread

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
]

credentials, _ = google.auth.default(scopes=SCOPES)

client = gspread.authorize(credentials)

spreadsheet = client.open_by_key(
    "1Y9gXrnXMz-INrT_JRk-Ok-VuZ6fX6rjYzNwhnlHi9SU"
)

worksheet = spreadsheet.worksheet("Stories")

worksheet.append_row([
    "TEST-001",
    "Google Sheets connection works"
])

print("Google Sheets write OK")