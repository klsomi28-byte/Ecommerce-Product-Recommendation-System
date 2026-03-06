import pandas as pd
from sqlalchemy import create_engine
import urllib

# Encode password properly
password = urllib.parse.quote_plus("Somi@2005")

engine = create_engine(f"mysql+mysqlconnector://root:{password}@localhost:3306/project1_db")

print("Connected Successfully ")

# ---------------------------
# Load FULL CSV Files (Desktop Path)
# ---------------------------

customers = pd.read_csv(r"C:\Users\Dell\Desktop\Olist data ana project\olist_customers_dataset.csv")
orders = pd.read_csv(r"C:\Users\Dell\Desktop\Olist data ana project\olist_orders_dataset.csv")
products = pd.read_csv(r"C:\Users\Dell\Desktop\Olist data ana project\olist_products_dataset.csv")
order_items=pd.read_csv(r"C:\Users\Dell\Desktop\Olist data ana project\olist_order_items_dataset_small.csv")
print("CSV Loaded Successfully ")

# Select only required columns
customers = customers[["customer_id","customer_unique_id","customer_city","customer_state"]]
orders = orders[["order_id","customer_id","order_purchase_timestamp"]]
order_items = order_items[["order_id","product_id","price"]]
products = products[["product_id","product_category_name"]]

# -------------------------------
# 3. Upload to MySQL
# -------------------------------

customers.to_sql("customers", con=engine, if_exists="append", index=False)
orders.to_sql("orders", con=engine, if_exists="append", index=False)
order_items.to_sql("order_items", con=engine, if_exists="append", index=False)
products.to_sql("products", con=engine, if_exists="append", index=False)

print("Data Uploaded Successfully ✅")

# -----------------------------------
# 4. Merge Data
# -----------------------------------

merged = order_items.merge(orders, on="order_id")
merged = merged.merge(customers, on="customer_id")
merged = merged.merge(products, on="product_id")
print(merged)
print("Data Merged Successfully ✅")

# -----------------------------------
# 5. Create Customer-Product Matrix
# -----------------------------------

customer_product = merged.pivot_table(
    index='customer_unique_id',
    columns='product_id',
    values='price',
    aggfunc='count',
    fill_value=0
)

print("Matrix Created ✅")

# -----------------------------------
# 6. Similarity Calculation
# -----------------------------------

from sklearn.metrics.pairwise import cosine_similarity

similarity = cosine_similarity(customer_product)

print("Similarity Calculated ✅")

# -----------------------------------
# 7. Recommend Products Function
# -----------------------------------





# Check if customer exists
def recommend_products(customer_id, top_n=5):
    
    if customer_id not in customer_product.index:
        print("Customer not found")
        return
    
    customer_index = list(customer_product.index).index(customer_id)
    
    similarity_scores = list(enumerate(similarity[customer_index]))
    similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
    
    similar_customers = [customer_product.index[i[0]] for i in similarity_scores[1:6]]
    
    recommended_products = customer_product.loc[similar_customers].sum().sort_values(ascending=False)
    
    already_bought = customer_product.loc[customer_id]
    recommended_products = recommended_products[already_bought == 0]
    
    recommended_products = recommended_products.head(top_n)
    
    # Convert to DataFrame
    recommended_df = pd.DataFrame(recommended_products).reset_index()
    recommended_df.columns = ["product_id", "score"]
    
    # Merge with products to get category
    recommended_df = recommended_df.merge(products, on="product_id", how="left")
    
    print("\nRecommended Products:")
    print(recommended_df[["product_id", "product_category_name"]])
    
    # Save for Power BI
    recommended_df.to_csv("recommended_products_output.csv", index=False)
    
    return recommended_df

sample_customer = customer_product.index[0]
recommend_products(sample_customer)

    
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(8,6))
sns.heatmap(similarity[:20,:20])
plt.title("Customer Similarity Heatmap")
plt.show()

sample_customer = customer_product.index[0]
result = recommend_products(sample_customer)
