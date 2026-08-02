# test_read.py
import pandas as pd

file_path = "data/darik.xlsx"

# خواندن فایل بدون هدر
df = pd.read_excel(file_path, header=None)

print("ردیف‌های اول:")
print(df.head(10))

print("\nردیف هدر:")
for idx in range(len(df)):
    if pd.notna(df.iloc[idx, 0]):
        if str(df.iloc[idx, 0]).strip() == 'تاریخ':
            print(f"ردیف {idx}: {df.iloc[idx].tolist()}")
            break

print("\nداده‌های بعد از هدر:")
header_idx = 1
data = df.iloc[header_idx + 1:]
print(data.head(5))