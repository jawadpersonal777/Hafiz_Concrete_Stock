import streamlit as st
from stack import Stack
import pandas as pd

import streamlit as st

st.set_page_config(
    page_title="My Streamlit App",
    page_icon="app_icon.png",
)

# Link the manifest
st.markdown(
    """
    <link rel="manifest" href="manifest.json">
    <meta name="theme-color" content="#0A84FF">
    """,
    unsafe_allow_html=True
)

# --- Custom CSS for Styling ---
def add_custom_css():
    st.markdown("""
        <style>
        /* Change background color */
        .stApp {
            background: linear-gradient(to right, #f9f9f9, #e6f2ff);
            color: #1a1a1a;
            font-family: 'Segoe UI', sans-serif;
        }

        /* Headers */
        h1, h2, h3 {
            color: #004080;
        }

        /* Success messages */
        .stSuccess {
            background-color: #d9f2d9;
            color: #006600;
            border-radius: 10px;
            padding: 10px;
        }

        /* Info box */
        .stInfo {
            background-color: #e6f0ff;
            color: #003366;
            border-radius: 10px;
            padding: 10px;
        }

        /* Tables */
        .stDataFrame, .stTable {
            background: white;
            border-radius: 12px;
            border: 1px solid #ccc;
            padding: 8px;
        }

        /* Buttons */
        button[kind="primary"] {
            background-color: #004080 !important;
            color: white !important;
            border-radius: 12px;
            font-weight: bold;
            transition: 0.3s;
        }
        button[kind="primary"]:hover {
            background-color: #0066cc !important;
            transform: scale(1.05);
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: #cce0ff;
            color: #003366;
            border-radius: 10px;
            padding: 10px 16px;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
            background-color: #004080;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

# Apply styles globally
add_custom_css()







# Descriptive slab sizes
slab_sizes = [
    "3'-0\" x 1'-6\"",
    "3'-0\" x 1'-0\"",
    "3'-6\" x 1'-6\"",
    "3'-6\" x 1'-0\"",
    "4'-0\" x 1'-6\"",
    "4'-0\" x 1'-0\"",
    "4'-6\" x 1'-6\"",
    "4'-6\" x 1'-0\"",
    "5'-0\" x 1'-6\"",
    "5'-6\" x 1'-6\"",
    "6'-0\" x 1'-6\"",
]

# Initialize the stack with persistent saving
if "stack" not in st.session_state:
    st.session_state.stack = Stack(sizes=slab_sizes)
stack = st.session_state.stack

import streamlit as st
from PIL import Image

# Load your slab image
image = Image.open("slab.png")

# Create two columns: title on left, image on right
col1, col2 = st.columns([3, 2])  # Adjust the ratio if needed

with col1:
    st.markdown("<h1 style='vertical-align: middle;'>🏗️ Slab Stock Management</h1>", unsafe_allow_html=True)

with col2:
    st.image(image, use_container_width=True)  # Updated parameter

# Tabs below header
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📦 Add / Remove",
    "🗑️ Remove",
    "📊 View Stock",
    "📝 Order Booking",
    "⚖️ Balance"
])


# --- Add Slabs ---
with tab1:
    st.header("Add Slabs")
    size = st.selectbox("Select slab size", slab_sizes)
    qty = st.number_input("How many slabs to add?", min_value=1, step=1)
    if st.button("Add", key="add_slabs"):
        msg = stack.add_slab(size, qty)
        st.success(msg)

# --- Remove Slabs ---
with tab2:
    st.header("Remove Slabs")
    size = st.selectbox("Select slab size", slab_sizes, key="remove_size_slabs")
    qty = st.number_input(
        "How many slabs to remove?", min_value=1, step=1, key="remove_qty_slabs"
    )
    if st.button("Remove", key="remove_slabs"):
        msg = stack.remove_slab(size, qty)
        if "Removed" in msg:
            st.success(msg)
        else:
            st.error(msg)

# -- View Stock --
with tab3:
    st.header("Current Stock")
    stock = stack.get_stock()

    # Convert stock to DataFrame and fix index to start from 1
    df = pd.DataFrame(
        {"Slab Size": list(stock.keys()), "Number of Slabs": list(stock.values())}
    )

    df.index = df.index + 1  # Make index start from 1
    st.table(df)
    total_slabs = df["Number of Slabs"].sum()
    st.success(f"Total Slabs in Stock = {total_slabs}")


# Initialize only once
if "slab_orders" not in st.session_state:
    st.session_state.slab_orders = []
if "slab_order_id" not in st.session_state:
    st.session_state.slab_order_id = 1

with tab4:
    st.header("Slab Order Booking")

    import json
    import os

    ORDERS_FILE = "slab_orders.json"

    # --- Load existing orders from file ---
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r") as f:
            st.session_state.slab_orders = json.load(f)
    else:
        if "slab_orders" not in st.session_state:
            st.session_state.slab_orders = []

    if "slab_order_id" not in st.session_state:
        st.session_state.slab_order_id = (
            max([o["id"] for o in st.session_state.slab_orders], default=0) + 1
        )

    # --- Order input fields ---
    size = st.selectbox("Select slab size", slab_sizes, key="order_size_slabs")
    qty = st.number_input(
        "Enter number of slabs", min_value=1, step=1, key="order_qty_slabs"
    )

    # --- Add new order ---
    if st.button("Add Order", key="add_order_slabs"):
        new_order = {"id": st.session_state.slab_order_id, "size": size, "qty": qty}
        st.session_state.slab_orders.append(new_order)
        st.session_state.slab_order_id += 1
        # Save to file
        with open(ORDERS_FILE, "w") as f:
            json.dump(st.session_state.slab_orders, f)
        st.success(f"Order #{new_order['id']} added")

    # --- Show current orders safely ---
    if st.session_state.slab_orders:
        st.subheader("Current Orders")
        for order in st.session_state.slab_orders.copy():
            col1, col2, col3 = st.columns([1, 2, 2])
            col1.write(f"**Order #{order['id']}**")
            col2.write(f"{order['size']} — {order['qty']} slabs")
            done_key = f"done_slab_{order['id']}"
            if col3.button("✅ Done", key=done_key):
                st.session_state.slab_orders.remove(order)
                # Save updated list to file
                with open(ORDERS_FILE, "w") as f:
                    json.dump(st.session_state.slab_orders, f)
                st.success(f"Order #{order['id']} delivered and removed")
    else:
        st.info("No active orders")



# --- Balance Tab ---
with tab5:
    st.header("⚖️ Balance Stock")

    # --- Slabs Balance ---
    st.subheader("Slabs Balance")
    stock = stack.get_stock()

    ordered_slabs = {size: 0 for size in slab_sizes}
    for order in st.session_state.slab_orders:
        ordered_slabs[order["size"]] += order["qty"]

    df_slabs = pd.DataFrame({
        "Slab Size": list(stock.keys()),
        "Stock": [stock[size] for size in stock.keys()],
        "Ordered": [ordered_slabs[size] for size in stock.keys()],
        "Balance": [stock[size] - ordered_slabs[size] for size in stock.keys()]
    })
    st.table(df_slabs)











import streamlit as st
from stack import GirderStack
import pandas as pd

# Girder Sizes
girder_sizes = [
    # 4 × 10 Girders
    "4' × 10\" × 10'-0\"",
    "4' × 10\" × 10'-6\"",
    "4' × 10\" × 11'-0\"",
    "4' × 10\" × 11'-6\"",
    "4' × 10\" × 12'-0\"",
    "4' × 10\" × 12'-6\"",
    "4' × 10\" × 13'-0\"",
    "4' × 10\" × 13'-6\"",
    "4' × 10\" × 14'-0\"",
    "4' × 10\" × 14'-6\"",
    "4' × 10\" × 15'-0\"",
    "4' × 10\" × 15'-6\"",
    "4' × 10\" × 16'-0\"",
    "4' × 10\" × 17'-0\"",
    "4' × 10\" × 18'-0\"",
    # 5 × 13 Girders
    "5' × 13\" × 19'-0\"",
    "5' × 13\" × 20'-0\"",
    "5' × 13\" × 21'-0\"",
    "5' × 13\" × 22'-0\"",
    "5' × 13\" × 23'-0\"",
    "5' × 13\" × 24'-0\"",
]

# Persistent state
if "girder_stack" not in st.session_state:
    st.session_state.girder_stack = GirderStack(sizes=girder_sizes)

stack = st.session_state.girder_stack

import streamlit as st
from PIL import Image

# Load your slab image
image = Image.open("girder.png")

# Create two columns: title on left, image on right
col1, col2 = st.columns([3, 2])  # Adjust the ratio if needed

with col1:
    st.markdown("<h1 style='vertical-align: middle;'>🏗️ Girder Stock Management</h1>", unsafe_allow_html=True)

with col2:
    st.image(image, use_container_width=True)  # Updated parameter

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📦 Add / Remove",
    "🗑️ Remove",
    "📊 View Stock",
    "📝 Order Booking",
    "⚖️ Balance"
])


# --- Add Girders ---
with tab1:
    st.header("Add Girders")
    size = st.selectbox("Select girder size", girder_sizes)
    qty = st.number_input("How many girders to add?", min_value=1, step=1)
    if st.button("Add", key="add_girders"):
        msg = stack.add_girder(size, qty)
        st.success(msg)

# --- Remove Girders ---
with tab2:
    st.header("Remove Girders")
    size = st.selectbox("Select girder size", girder_sizes, key="remove_size_girders")
    qty = st.number_input(
        "How many girders to remove?", min_value=1, step=1, key="remove_qty_girders"
    )
    if st.button("Remove", key="remove_girders"):
        msg = stack.remove_girder(size, qty)
        if "Removed" in msg:
            st.success(msg)
        else:
            st.error(msg)

# --- View Stock ---
with tab3:
    st.header("Current Stock")

    stock = stack.get_stock()
    df = pd.DataFrame(
        {"Girder Size": list(stock.keys()), "Number of Girders": list(stock.values())}
    )
    df.index = df.index + 1
    st.table(df)
    total_girders = df["Number of Girders"].sum()
    st.success(f"Total Girders in Stock = {total_girders}")


# Initialize only once
if "girder_orders" not in st.session_state:
    st.session_state.girder_orders = []
if "girder_order_id" not in st.session_state:
    st.session_state.girder_order_id = 1

with tab4:
    st.header("Girder Order Booking")

    import json
    import os

    ORDERS_FILE = "girder_orders.json"

    # --- Load existing orders from file ---
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r") as f:
            st.session_state.girder_orders = json.load(f)
    else:
        if "girder_orders" not in st.session_state:
            st.session_state.girder_orders = []

    if "girder_order_id" not in st.session_state:
        st.session_state.girder_order_id = (
            max([o["id"] for o in st.session_state.girder_orders], default=0) + 1
        )

    # --- Order input fields ---
    size = st.selectbox("Select girder size", girder_sizes, key="order_size_girders")
    qty = st.number_input(
        "Enter number of girders", min_value=1, step=1, key="order_qty_girders"
    )

    # --- Add new order ---
    if st.button("Add Order", key="add_order_girders"):
        new_order = {"id": st.session_state.girder_order_id, "size": size, "qty": qty}
        st.session_state.girder_orders.append(new_order)
        st.session_state.girder_order_id += 1
        # Save to file
        with open(ORDERS_FILE, "w") as f:
            json.dump(st.session_state.girder_orders, f)
        st.success(f"Order #{new_order['id']} added")

    # --- Show current orders safely ---
    if st.session_state.girder_orders:
        st.subheader("Current Orders")
        for order in st.session_state.girder_orders.copy():
            col1, col2, col3 = st.columns([1, 2, 2])
            col1.write(f"**Order #{order['id']}**")
            col2.write(f"{order['size']} — {order['qty']} girders")
            done_key = f"done_girder_{order['id']}"
            if col3.button("✅ Done", key=done_key):
                st.session_state.girder_orders.remove(order)
                # Save updated list to file
                with open(ORDERS_FILE, "w") as f:
                    json.dump(st.session_state.girder_orders, f)
                st.success(f"Order #{order['id']} delivered and removed")
    else:
        st.info("No active orders")


with tab5:
    st.header("⚖️ Balance Stock")

    # --- Girders Balance ---
    st.subheader("Girders Balance")
    stock_girders = stack.get_stock()


    ordered_girders = {size: 0 for size in girder_sizes}
    for order in st.session_state.girder_orders:
        ordered_girders[order["size"]] += order["qty"]

    df_girders = pd.DataFrame({
        "Girder Size": list(stock_girders.keys()),
        "Stock": [stock_girders[size] for size in stock_girders.keys()],
        "Ordered": [ordered_girders[size] for size in stock_girders.keys()],
        "Balance": [stock_girders[size] - ordered_girders[size] for size in stock_girders.keys()]
    })
    st.table(df_girders)
