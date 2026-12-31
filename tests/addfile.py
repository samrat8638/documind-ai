import pandas as pd

data = {
    "Product": ["Tea", "Coffee", "Sugar", "Milk"],
    "Quantity": [100, 50, 80, 40],
    "Sales": [5000, 3000, 4000, 2000]
}

df = pd.DataFrame(data)

df.to_excel("data/test.xlsx", index=False)

print("Test Excel created successfully!")