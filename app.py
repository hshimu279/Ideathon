
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from database.database import initialize_database
from database.analytics import get_restaurant_analytics
from database.recommendations import get_food_recommendations
from database.auth import register_user, login_user, get_restaurant_details

from database.food import (
    add_food,
    get_restaurant_foods,
    update_food_availability,
    delete_food,
    get_marketplace_foods,
    place_orders,
    get_customer_orders,
    get_restaurant_orders,
    update_order_status
)


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="ResQFood",
    page_icon="🍱",
    layout="wide"
)

initialize_database()


# =========================================
# CUSTOM DESIGN - FOOD SAVER THEME
# =========================================

st.markdown("""
<style>

.stApp {
    background-color: #F2EFE5;
    color: #0B3448;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #0B3448;
}

[data-testid="stSidebar"] * {
    color: #F2EFE5;
}

[data-testid="stSidebar"] h1 {
    color: #C5F51D !important;
    font-weight: 800;
}

[data-testid="stSidebar"] button {
    background-color: #C5F51D;
    color: #0B3448 !important;
    border-radius: 10px;
    border: none;
    font-weight: 700;
}

/* HEADINGS */

h1, h2, h3 {
    color: #0B3448 !important;
    font-weight: 800;
}

/* HERO */

.hero {
    background: #0B3448;
    padding: 45px;
    border-radius: 22px;
    color: #F2EFE5;
    border-bottom: 7px solid #C5F51D;
}

.hero h1 {
    color: #C5F51D !important;
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #F2EFE5 !important;
    font-size: 17px;
}

/* SECTION HEADINGS */

.section-title {
    color: #0B3448;
    font-size: 27px;
    font-weight: 800;
    margin-top: 22px;
    margin-bottom: 15px;
}

/* FOOD CARDS */

.food-card {
    background-color: #F2EFE5;
    border: 2px solid #0B3448;
    border-radius: 18px;
    padding: 22px;
    min-height: 210px;
    box-shadow: 0 5px 15px rgba(11, 52, 72, 0.08);
}

.food-card h3,
.food-card p {
    color: #0B3448 !important;
}

/* PRICE */

.price {
    color: #0B3448;
    font-size: 25px;
    font-weight: 800;
}

.old-price {
    color: #77776F;
    text-decoration: line-through;
}

/* BUTTONS */

.stButton > button {
    background-color: #C5F51D;
    color: #0B3448;
    border: 2px solid #0B3448;
    border-radius: 11px;
    min-height: 43px;
    font-weight: 700;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background-color: #0B3448;
    color: #C5F51D;
    border: 2px solid #C5F51D;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: #FFFFFF;
    color: #0B3448;
    border-radius: 9px;
    border: 1px solid #0B3448;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #FFFFFF;
    border-radius: 9px;
}

/* METRICS */

[data-testid="stMetric"] {
    background-color: #0B3448;
    padding: 18px;
    border-radius: 14px;
    border-bottom: 5px solid #C5F51D;
}

[data-testid="stMetricLabel"] {
    color: #F2EFE5 !important;
}

[data-testid="stMetricValue"] {
    color: #C5F51D !important;
}

/* CONTAINERS */

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 15px;
    border-color: #0B3448;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #F2EFE5;
    border-radius: 9px;
    color: #0B3448;
}

.stTabs [aria-selected="true"] {
    background-color: #C5F51D !important;
    color: #0B3448 !important;
}

/* DIVIDERS */

hr {
    border-color: #0B3448;
    opacity: 0.2;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# SESSION STATE
# =========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "listing_message" not in st.session_state:
    st.session_state.listing_message = None


# =========================================
# SIDEBAR
# =========================================

with st.sidebar:

    st.markdown(
        "<h1 style='text-align:center;'>🍱 ResQFood</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>Save Food. Save Money.</p>",
        unsafe_allow_html=True
    )

    st.divider()

    if st.session_state.user:

        user = st.session_state.user

        st.success("Welcome, " + user["name"])

        if user["role"] == "customer":
            menu = ["Customer Dashboard"]
        else:
            menu = ["Restaurant Dashboard"]

        selected = st.radio("MAIN MENU", menu)

        if selected:
            st.session_state.page = selected

        if st.button("Logout", use_container_width=True):

            st.session_state.user = None
            st.session_state.page = "Home"
            st.session_state.cart = {}
            st.session_state.listing_message = None

            st.rerun()

    else:

        selected = st.radio(
            "MAIN MENU",
            [
                "Home",
                "Customer Register",
                "Customer Login",
                "Restaurant Register",
                "Restaurant Login",
                "About Us",
                "Contact"
            ]
        )

        st.session_state.page = selected

    st.divider()

    st.markdown("### 🌱 Our Mission")

    st.write(
        "Reducing food wastage through technology "
        "and affordable food."
    )


page = st.session_state.page


# =========================================
# HOME PAGE
# =========================================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>Save Food. Save Money. 🌱</h1>
        <p>
            Discover eligible surplus food from nearby restaurants
            at discounted prices.
        </p>
        <p>
            Together, let's build a world with less food waste.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Welcome to ResQFood 🍱</div>',
        unsafe_allow_html=True
    )

    st.write("Affordable food. Sustainable future.")

    st.markdown(
        '<div class="section-title">Our Impact</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🍽️ Meals Rescued", "1,250")
    c2.metric("🏪 Restaurants", "85")
    c3.metric("💰 Customer Savings", "₹45K")
    c4.metric("🌱 Food Saved", "320 kg")

    st.caption("Illustrative demonstration figures.")

    st.divider()

    st.markdown(
        '<div class="section-title">Why Choose ResQFood?</div>',
        unsafe_allow_html=True
    )

    f1, f2, f3 = st.columns(3)

    with f1:
        st.info(
            "🏪 **For Restaurants**\n\n"
            "Sell eligible surplus food and recover revenue."
        )

    with f2:
        st.info(
            "🛒 **For Customers**\n\n"
            "Discover delicious food at discounted prices."
        )

    with f3:
        st.info(
            "🤖 **AI Powered**\n\n"
            "Predict demand and manage food inventory."
        )

    st.divider()

    st.markdown(
        '<div class="section-title">Popular Food Deals 🔥</div>',
        unsafe_allow_html=True
    )

    food1, food2, food3 = st.columns(3)

    with food1:
        st.markdown("""
        <div class="food-card">
            <h3>🍔 Veg Burger</h3>
            <p>Fresh and delicious burger</p>
            <span class="price">₹60</span>
            <span class="old-price"> ₹120</span>
            <p>50% OFF</p>
            <p>📍 Knowledge Park 2</p>
        </div>
        """, unsafe_allow_html=True)

    with food2:
        st.markdown("""
        <div class="food-card">
            <h3>🍕 Cheese Pizza</h3>
            <p>Delicious cheese pizza</p>
            <span class="price">₹100</span>
            <span class="old-price"> ₹200</span>
            <p>50% OFF</p>
            <p>📍 Pari Chowk</p>
        </div>
        """, unsafe_allow_html=True)

    with food3:
        st.markdown("""
        <div class="food-card">
            <h3>🥪 Sandwich</h3>
            <p>Fresh vegetable sandwich</p>
            <span class="price">₹40</span>
            <span class="old-price"> ₹80</span>
            <p>50% OFF</p>
            <p>📍 Knowledge Park 3</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<div class="section-title">Get Started with ResQFood</div>',
        unsafe_allow_html=True
    )

    a, b = st.columns(2)

    with a:

        if st.button(
            "🛒 Customer Register",
            use_container_width=True
        ):

            st.session_state.page = "Customer Register"
            st.rerun()

    with b:

        if st.button(
            "🏪 Restaurant Register",
            use_container_width=True
        ):

            st.session_state.page = "Restaurant Register"
            st.rerun()


# =========================================
# CUSTOMER REGISTRATION
# =========================================

elif page == "Customer Register":

    st.title("🛒 Customer Registration")

    with st.form("customer_register"):

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button(
            "Create Customer Account",
            use_container_width=True
        )

        if submitted:

            if not all([
                name.strip(),
                email.strip(),
                password,
                confirm
            ]):

                st.error("Please fill in all fields.")

            elif "@" not in email or "." not in email:

                st.error("Please enter a valid email address.")

            elif len(password) < 8:

                st.error("Password must contain at least 8 characters.")

            elif password != confirm:

                st.error("Passwords do not match.")

            else:

                success, message = register_user(
                    name,
                    email,
                    password,
                    "customer"
                )

                if success:
                    st.success(message)
                    st.info(
                        "Now go to Customer Login to access your account."
                    )
                else:
                    st.error(message)


# =========================================
# RESTAURANT REGISTRATION
# =========================================

elif page == "Restaurant Register":

    st.title("🏪 Restaurant Registration")

    with st.form("restaurant_register"):

        owner_name = st.text_input("Owner Name")
        restaurant_name = st.text_input("Restaurant Name")
        address = st.text_area("Restaurant Address")
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button(
            "Create Restaurant Account",
            use_container_width=True
        )

        if submitted:

            if not all([
                owner_name.strip(),
                restaurant_name.strip(),
                address.strip(),
                email.strip(),
                password,
                confirm
            ]):

                st.error("Please fill in all required fields.")

            elif "@" not in email or "." not in email:

                st.error("Please enter a valid email address.")

            elif len(password) < 8:

                st.error("Password must contain at least 8 characters.")

            elif password != confirm:

                st.error("Passwords do not match.")

            else:

                success, message = register_user(
                    owner_name,
                    email,
                    password,
                    "restaurant",
                    restaurant_name,
                    address,
                    phone
                )

                if success:
                    st.success(message)
                    st.info(
                        "Now go to Restaurant Login to access your account."
                    )
                else:
                    st.error(message)


# =========================================
# CUSTOMER LOGIN
# =========================================

elif page == "Customer Login":

    st.title("🛒 Customer Login")

    with st.form("customer_login"):

        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            if not email.strip() or not password:

                st.error("Please enter your email and password.")

            else:

                user = login_user(email, password, "customer")

                if user:

                    st.session_state.user = user
                    st.session_state.page = "Customer Dashboard"

                    st.rerun()

                else:
                    st.error("Invalid email or password.")


# =========================================
# RESTAURANT LOGIN
# =========================================

elif page == "Restaurant Login":

    st.title("🏪 Restaurant Login")

    with st.form("restaurant_login"):

        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            if not email.strip() or not password:

                st.error("Please enter your email and password.")

            else:

                user = login_user(email, password, "restaurant")

                if user:

                    st.session_state.user = user
                    st.session_state.page = "Restaurant Dashboard"

                    st.rerun()

                else:
                    st.error("Invalid email or password.")


# =========================================
# CUSTOMER DASHBOARD
# =========================================

elif page == "Customer Dashboard":

    user = st.session_state.user

    st.title("🛒 Customer Dashboard")

    st.success("Welcome, " + user["name"] + "!")

    st.markdown(
        '<div class="section-title">Explore Available Food 🍱</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Discover eligible surplus food from restaurants at discounted prices. "
        "Only active listings with a safety declaration and a future "
        "consumption deadline are shown."
    )

    search_col, category_col = st.columns([2, 1])

    with search_col:

        search = st.text_input(
            "🔍 Search food",
            placeholder="Search burger, pizza, sandwich..."
        )

    with category_col:

        category = st.selectbox(
            "Choose Category",
            [
                "All",
                "Breakfast",
                "Lunch",
                "Dinner",
                "Snacks",
                "Fast Food",
                "Desserts",
                "Beverages",
                "Other"
            ]
        )

    # =====================================
    # FOOD RECOMMENDATIONS
    # =====================================

    st.divider()

    st.subheader("🤖 Recommended Deals For You")

    st.caption(
        "Available eligible listings are ranked by discount percentage."
    )

    try:

        recommendations = get_food_recommendations()

    except Exception as error:

        recommendations = []

        st.warning(
            "Recommendations could not be loaded. "
            "Please check database/recommendations.py."
        )

    if recommendations:

        recommendation_columns = st.columns(3)

        for index, food in enumerate(recommendations[:6]):

            (
                food_id,
                food_name,
                description,
                food_category,
                original_price,
                discounted_price,
                quantity,
                consume_by
            ) = food

            original_price = float(original_price or 0)
            discounted_price = float(discounted_price or 0)

            discount = (
                ((original_price - discounted_price) / original_price) * 100
                if original_price > 0 else 0
            )

            with recommendation_columns[index % 3]:

                with st.container(border=True):

                    st.markdown("### 🍽️ " + str(food_name))

                    st.write(
                        description or "No description available."
                    )

                    st.caption(
                        "Category: " + str(food_category)
                    )

                    st.markdown(
                        f'<span class="price">₹{discounted_price:.2f}</span> '
                        f'<span class="old-price">₹{original_price:.2f}</span>',
                        unsafe_allow_html=True
                    )

                    st.success(f"{discount:.0f}% OFF")

                    st.write(
                        "Available quantity: " + str(quantity)
                    )

                    st.caption(
                        "Consume by: " + str(consume_by)
                    )

    else:

        st.info("No recommended food deals are available right now.")

    # =====================================
    # AVAILABLE FOOD LISTINGS
    # =====================================

    foods = get_marketplace_foods(search, category)

    st.divider()

    st.subheader("Available Food Deals")

    if not foods:

        st.info(
            "No food listings found. Try another search or category."
        )

    else:

        st.caption(
            "Available listings: " + str(len(foods))
        )

        food_columns = st.columns(2)

        for index, food in enumerate(foods):

            with food_columns[index % 2]:

                original_price = float(food["original_price"])
                discounted_price = float(food["discounted_price"])

                discount = (
                    round(
                        ((original_price - discounted_price) / original_price) * 100
                    )
                    if original_price > 0 else 0
                )

                with st.container(border=True):

                    st.markdown(
                        "### 🍽️ " + food["food_name"]
                    )

                    st.write(
                        food["description"] or "No description available."
                    )

                    st.markdown(
                        f'<span class="price">₹{discounted_price:.2f}</span> '
                        f'<span class="old-price">₹{original_price:.2f}</span>',
                        unsafe_allow_html=True
                    )

                    if discount > 0:
                        st.success(str(discount) + "% OFF")

                    st.write(
                        "**Restaurant:** " + food["restaurant_name"]
                    )

                    st.write(
                        "**Category:** " + str(food["category"])
                    )

                    st.write(
                        "**Location:** " + str(food["address"])
                    )

                    st.write(
                        "**Available quantity:** " +
                        str(food["available_quantity"])
                    )

                    try:

                        deadline = datetime.fromisoformat(
                            food["consume_by"]
                        )

                        st.warning(
                            "Consume by: " +
                            deadline.strftime("%d-%m-%Y %I:%M %p")
                        )

                    except (ValueError, TypeError):

                        st.warning(
                            "Consumption deadline unavailable."
                        )

                    food_id = int(food["food_id"])

                    selected_quantity = st.number_input(
                        "Select quantity",
                        min_value=1,
                        max_value=int(food["available_quantity"]),
                        value=1,
                        step=1,
                        key="quantity_" + str(food_id)
                    )

                    if st.button(
                        "🛒 Add to Cart",
                        key="add_cart_" + str(food_id),
                        use_container_width=True
                    ):

                        existing_quantity = (
                            st.session_state.cart
                            .get(food_id, {})
                            .get("quantity", 0)
                        )

                        new_quantity = (
                            existing_quantity + int(selected_quantity)
                        )

                        if new_quantity > int(food["available_quantity"]):

                            st.error(
                                "You cannot add more than the available quantity."
                            )

                        else:

                            st.session_state.cart[food_id] = {
                                "food_id": food_id,
                                "food_name": food["food_name"],
                                "restaurant_name": food["restaurant_name"],
                                "price": discounted_price,
                                "quantity": new_quantity
                            }

                            st.success("Food added to your cart!")

                            st.rerun()

    # =====================================
    # SHOPPING CART AND CHECKOUT
    # =====================================

    st.divider()

    st.markdown(
        '<div class="section-title">🛍️ Your Shopping Cart</div>',
        unsafe_allow_html=True
    )

    cart = st.session_state.cart

    if not cart:

        st.info(
            "Your cart is empty. Add some food items to get started."
        )

    else:

        total_amount = 0.0

        for food_id, item in list(cart.items()):

            line_total = (
                float(item["price"]) * int(item["quantity"])
            )

            total_amount += line_total

            with st.container(border=True):

                cart_col1, cart_col2, cart_col3 = st.columns([3, 1, 1])

                with cart_col1:

                    st.write(
                        "**" + item["food_name"] + "**"
                    )

                    st.caption(
                        item["restaurant_name"]
                    )

                with cart_col2:

                    st.write(
                        str(item["quantity"]) +
                        " × ₹" + f'{float(item["price"]):.2f}'
                    )

                with cart_col3:

                    st.write(
                        "**₹" + f"{line_total:.2f}" + "**"
                    )

                    if st.button(
                        "Remove",
                        key="remove_cart_" + str(food_id)
                    ):

                        del st.session_state.cart[food_id]

                        st.rerun()

        st.subheader(
            "Cart Total: ₹" + f"{total_amount:.2f}"
        )

        st.caption(
            "Orders are created separately for each restaurant. "
            "This prototype currently supports restaurant pickup; "
            "online payment and delivery are not connected."
        )

        checkout_col1, checkout_col2 = st.columns(2)

        with checkout_col1:

            if st.button(
                "✅ Place Order",
                use_container_width=True
            ):

                success, message, order_ids = place_orders(
                    user["user_id"],
                    st.session_state.cart
                )

                if success:

                    st.session_state.cart = {}

                    st.success(
                        message + " Order ID(s): " +
                        ", ".join(map(str, order_ids))
                    )

                    st.rerun()

                else:

                    st.error(message)

        with checkout_col2:

            if st.button(
                "🗑️ Clear Cart",
                use_container_width=True
            ):

                st.session_state.cart = {}

                st.rerun()

    # =====================================
    # CUSTOMER ORDER HISTORY
    # =====================================

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Your Orders</div>',
        unsafe_allow_html=True
    )

    customer_orders = get_customer_orders(user["user_id"])

    if not customer_orders:

        st.info(
            "You have not placed any orders yet."
        )

    else:

        orders_by_id = {}

        for row in customer_orders:

            orders_by_id.setdefault(
                row["order_id"], []
            ).append(row)

        for order_id, rows in orders_by_id.items():

            first = rows[0]

            with st.container(border=True):

                st.markdown(
                    "**Order #" + str(order_id) + "**"
                )

                st.write(
                    "**Restaurant:** " + first["restaurant_name"]
                )

                st.write(
                    "**Status:** " + first["order_status"]
                )

                st.write(
                    "**Order date:** " + str(first["order_date"])
                )

                for row in rows:

                    st.write(
                        "• " + row["food_name"] + " — " +
                        str(row["quantity"]) + " × ₹" +
                        f'{float(row["item_price"]):.2f}'
                    )

                st.write(
                    "**Total: ₹" +
                    f'{float(first["total_amount"]):.2f}' + "**"
                )


# =========================================
# RESTAURANT DASHBOARD
# =========================================

elif page == "Restaurant Dashboard":

    user = st.session_state.user

    st.title("🏪 Restaurant Dashboard")

    st.success("Welcome, " + user["name"] + "!")

    restaurant = get_restaurant_details(user["user_id"])

    if not restaurant:

        st.error(
            "Restaurant details could not be found."
        )

    else:

        restaurant_id = restaurant["restaurant_id"]

        st.subheader(
            restaurant["restaurant_name"]
        )

        st.write(
            "📍 " + restaurant["address"]
        )

        if restaurant["phone"]:
            st.write("📞 " + restaurant["phone"])

        st.divider()

        # =====================================
        # DASHBOARD TABS
        # =====================================

        add_tab, manage_tab, orders_tab, analytics_tab = st.tabs([
            "➕ Add Food",
            "📦 Manage Food",
            "🧾 Orders",
            "📊 Analytics"
        ])

        # =====================================
        # ADD FOOD TAB
        # =====================================

        with add_tab:

            st.subheader("Add Surplus Food")

            st.write(
                "Add food that is unsold but still safe to consume."
            )

            with st.form("add_food_form"):

                food_name = st.text_input(
                    "Food Name",
                    placeholder="Example: Veg Burger"
                )

                description = st.text_area(
                    "Food Description",
                    placeholder="Describe your food..."
                )

                category = st.selectbox(
                    "Food Category",
                    [
                        "Breakfast",
                        "Lunch",
                        "Dinner",
                        "Snacks",
                        "Fast Food",
                        "Desserts",
                        "Beverages",
                        "Other"
                    ]
                )

                col1, col2 = st.columns(2)

                with col1:

                    original_price = st.number_input(
                        "Original Price (₹)",
                        min_value=1.0,
                        value=100.0,
                        step=5.0
                    )

                with col2:

                    discounted_price = st.number_input(
                        "Discounted Price (₹)",
                        min_value=0.0,
                        value=50.0,
                        step=5.0
                    )

                quantity = st.number_input(
                    "Available Quantity",
                    min_value=1,
                    value=5,
                    step=1
                )

                st.markdown("### Food Timing")

                col3, col4 = st.columns(2)

                now = datetime.now()

                with col3:

                    prepared_date = st.date_input(
                        "Preparation Date",
                        value=now.date()
                    )

                    prepared_time = st.time_input(
                        "Preparation Time",
                        value=now.time().replace(
                            second=0,
                            microsecond=0
                        )
                    )

                with col4:

                    deadline_default = now + timedelta(hours=3)

                    consume_date = st.date_input(
                        "Consume By Date",
                        value=deadline_default.date(),
                        key="consume_date"
                    )

                    consume_time = st.time_input(
                        "Consume By Time",
                        value=deadline_default.time().replace(
                            second=0,
                            microsecond=0
                        )
                    )

                st.warning(
                    "Only list food that is properly stored and "
                    "still safe to consume. Never list spoiled, "
                    "expired or improperly handled food."
                )

                safety_verified = st.checkbox(
                    "I confirm that this food has been checked "
                    "and is safe to offer within the stated "
                    "consumption deadline."
                )

                submitted = st.form_submit_button(
                    "Add Food Listing",
                    use_container_width=True
                )

                if submitted:

                    prepared_at = datetime.combine(
                        prepared_date,
                        prepared_time
                    )

                    consume_by = datetime.combine(
                        consume_date,
                        consume_time
                    )

                    current_time = datetime.now()

                    if not food_name.strip():

                        st.error("Please enter the food name.")

                    elif discounted_price > original_price:

                        st.error(
                            "Discounted price cannot be greater "
                            "than original price."
                        )

                    elif prepared_at > current_time:

                        st.error(
                            "Preparation time cannot be in the future."
                        )

                    elif consume_by <= current_time:

                        st.error(
                            "Consumption deadline must be in the future."
                        )

                    elif consume_by <= prepared_at:

                        st.error(
                            "Consumption deadline must be after preparation time."
                        )

                    elif not safety_verified:

                        st.error(
                            "Please confirm the food safety declaration "
                            "before submitting."
                        )

                    else:

                        success, message = add_food(
                            restaurant_id,
                            food_name,
                            description,
                            category,
                            original_price,
                            discounted_price,
                            int(quantity),
                            prepared_at.isoformat(timespec="seconds"),
                            consume_by.isoformat(timespec="seconds"),
                            safety_verified
                        )

                        if success:

                            st.success(message)
                            st.rerun()

                        else:

                            st.error(message)

        # =====================================
        # MANAGE FOOD TAB
        # =====================================

        with manage_tab:

            st.subheader("Your Food Listings")

            # Show the result of the previous action
            if st.session_state.listing_message:

                message_type, message = (
                    st.session_state.listing_message
                )

                if message_type == "success":
                    st.success(message)
                else:
                    st.error(message)

                st.session_state.listing_message = None

            foods = get_restaurant_foods(restaurant_id)

            if not foods:

                st.info(
                    "You have not added any food items yet."
                )

            else:

                st.write(
                    "Total food listings: " + str(len(foods))
                )

                for food in foods:

                    food_id = int(food["food_id"])

                    try:

                        deadline = datetime.fromisoformat(
                            food["consume_by"]
                        )

                        is_expired = deadline <= datetime.now()

                    except (ValueError, TypeError):

                        deadline = None
                        is_expired = True

                    is_active = (
                        food["is_available"] == 1
                        and food["safety_verified"] == 1
                        and not is_expired
                        and food["available_quantity"] > 0
                    )

                    with st.container(border=True):

                        col1, col2 = st.columns([3, 1])

                        with col1:

                            st.markdown(
                                "### " + food["food_name"]
                            )

                            st.write(
                                food["description"] or "No description"
                            )

                            st.write(
                                "**Category:** " +
                                str(food["category"])
                            )

                            st.write(
                                "**Price:** ₹" +
                                str(food["discounted_price"]) +
                                " (Original: ₹" +
                                str(food["original_price"]) + ")"
                            )

                            st.write(
                                "**Quantity:** " +
                                str(food["available_quantity"])
                            )

                            if deadline:

                                st.write(
                                    "**Consume by:** " +
                                    deadline.strftime("%d-%m-%Y %I:%M %p")
                                )

                            if is_expired:

                                st.error(
                                    "Expired or invalid deadline – unavailable"
                                )

                            elif not food["safety_verified"]:

                                st.warning(
                                    "Safety confirmation missing – unavailable"
                                )

                            elif food["available_quantity"] <= 0:

                                st.warning("Out of stock")

                            elif is_active:

                                st.success(
                                    "Available for marketplace"
                                )

                            else:

                                st.info("Currently unavailable")

                        with col2:

                            st.write("**Listing controls**")

                            # MARK UNAVAILABLE
                            if food["is_available"] == 1:

                                if st.button(
                                    "Mark Unavailable",
                                    key="off_" + str(food_id),
                                    use_container_width=True
                                ):

                                    result = update_food_availability(
                                        food_id,
                                        restaurant_id,
                                        False
                                    )

                                    if result:

                                        st.session_state.listing_message = (
                                            "success",
                                            "Listing marked unavailable."
                                        )

                                    else:

                                        st.session_state.listing_message = (
                                            "error",
                                            "Could not update this listing."
                                        )

                                    st.rerun()

                            # MAKE AVAILABLE
                            else:

                                can_reactivate = (
                                    food["safety_verified"] == 1
                                    and not is_expired
                                    and food["available_quantity"] > 0
                                )

                                if can_reactivate:

                                    if st.button(
                                        "Make Available",
                                        key="on_" + str(food_id),
                                        use_container_width=True
                                    ):

                                        result = update_food_availability(
                                            food_id,
                                            restaurant_id,
                                            True
                                        )

                                        if result:

                                            st.session_state.listing_message = (
                                                "success",
                                                "Listing is now available."
                                            )

                                        else:

                                            st.session_state.listing_message = (
                                                "error",
                                                "Could not update this listing."
                                            )

                                        st.rerun()

                                else:

                                    st.caption(
                                        "Cannot reactivate this listing."
                                    )

                            st.divider()

                            # DELETE LISTING
                            if st.button(
                                "🗑️ Delete Listing",
                                key="delete_" + str(food_id),
                                use_container_width=True
                            ):

                                try:

                                    result = delete_food(
                                        food_id,
                                        restaurant_id
                                    )

                                    if isinstance(result, tuple):

                                        success, message = result

                                    else:

                                        success = bool(result)

                                        message = (
                                            "Listing deleted successfully!"
                                            if success
                                            else "Could not delete this listing."
                                        )

                                    if success:

                                        st.session_state.listing_message = (
                                            "success",
                                            message
                                        )

                                    else:

                                        st.session_state.listing_message = (
                                            "error",
                                            message
                                        )

                                except Exception as error:

                                    st.session_state.listing_message = (
                                        "error",
                                        "Deletion failed: " + str(error)
                                    )

                                st.rerun()

        # =====================================
        # RESTAURANT ANALYTICS TAB
        # =====================================

        with analytics_tab:

            st.subheader("📊 Restaurant Performance")

            analytics = get_restaurant_analytics(restaurant_id)

            summary = analytics["summary"]

            metric1, metric2, metric3, metric4 = st.columns(4)

            metric1.metric(
                "Total Orders",
                int(summary["total_orders"] or 0)
            )

            metric2.metric(
                "Revenue",
                "₹" + f'{float(summary["total_revenue"] or 0):,.2f}'
            )

            metric3.metric(
                "Items Sold",
                int(summary["items_sold"] or 0)
            )

            metric4.metric(
                "Completed Orders",
                int(summary["completed_orders"] or 0)
            )

            st.caption(
                "Cancelled orders are excluded from sales and revenue calculations."
            )

            st.divider()

            if not analytics["best_sellers"]:

                st.info(
                    "No completed sales data yet. Once customers place orders, "
                    "your analytics will appear here."
                )

            else:

                left_chart, right_chart = st.columns(2)

                with left_chart:

                    st.markdown("#### 🏆 Best-Selling Food")

                    best_df = pd.DataFrame(
                        analytics["best_sellers"]
                    )

                    st.bar_chart(
                        best_df.set_index("food_name")["quantity_sold"]
                    )

                    st.dataframe(
                        best_df,
                        use_container_width=True,
                        hide_index=True
                    )

                with right_chart:

                    st.markdown("#### 🍽️ Sales by Category")

                    category_df = pd.DataFrame(
                        analytics["category_sales"]
                    )

                    st.bar_chart(
                        category_df.set_index("category")["quantity_sold"]
                    )

                    st.dataframe(
                        category_df,
                        use_container_width=True,
                        hide_index=True
                    )

                st.markdown("#### 📅 Daily Sales Trend")

                if analytics["daily_sales"]:

                    daily_df = pd.DataFrame(
                        analytics["daily_sales"]
                    )

                    daily_df["order_day"] = pd.to_datetime(
                        daily_df["order_day"]
                    )

                    daily_df = daily_df.set_index("order_day")

                    st.line_chart(
                        daily_df[["quantity_sold", "revenue"]]
                    )

                else:

                    st.info(
                        "Daily sales trend will appear after orders are placed."
                    )

            st.info(
                "Demand forecasting will be added after enough order history "
                "is collected. This dashboard currently reports actual sales, "
                "not AI predictions."
            )

        # =====================================
        # RESTAURANT ORDERS TAB
        # =====================================

        with orders_tab:

            st.subheader("Customer Orders")

            restaurant_orders = get_restaurant_orders(
                restaurant_id
            )

            if not restaurant_orders:

                st.info(
                    "No customer orders have been placed yet."
                )

            else:

                orders_by_id = {}

                for row in restaurant_orders:

                    orders_by_id.setdefault(
                        row["order_id"], []
                    ).append(row)

                for order_id, rows in orders_by_id.items():

                    first = rows[0]

                    with st.container(border=True):

                        st.markdown(
                            "### Order #" + str(order_id)
                        )

                        st.write(
                            "**Customer:** " + first["customer_name"]
                        )

                        st.write(
                            "**Email:** " + first["customer_email"]
                        )

                        st.write(
                            "**Order date:** " + str(first["order_date"])
                        )

                        st.write(
                            "**Current status:** " + first["order_status"]
                        )

                        for row in rows:

                            st.write(
                                "• " + row["food_name"] + " — " +
                                str(row["quantity"]) + " × ₹" +
                                f'{float(row["item_price"]):.2f}'
                            )

                        st.write(
                            "**Order total: ₹" +
                            f'{float(first["total_amount"]):.2f}' + "**"
                        )

                        status_options = [
                            "Pending",
                            "Confirmed",
                            "Preparing",
                            "Ready for Pickup",
                            "Completed",
                            "Cancelled"
                        ]

                        current_status = first["order_status"]

                        selected_status = st.selectbox(
                            "Update order status",
                            status_options,
                            index=(
                                status_options.index(current_status)
                                if current_status in status_options else 0
                            ),
                            key="order_status_" + str(order_id)
                        )

                        if st.button(
                            "Update Status",
                            key="update_order_" + str(order_id)
                        ):

                            if selected_status == "Pending":

                                st.warning(
                                    "Choose a status other than Pending "
                                    "to update this order."
                                )

                            elif update_order_status(
                                order_id,
                                restaurant_id,
                                selected_status
                            ):

                                st.success(
                                    "Order status updated."
                                )

                                st.rerun()

                            else:

                                st.error(
                                    "Could not update this order."
                                )


# =========================================
# ABOUT US
# =========================================

elif page == "About Us":

    st.title("About ResQFood 🌱")

    st.markdown("""
    ResQFood is an AI-powered surplus food marketplace.

    Our objectives:

    - Reduce avoidable food wastage.
    - Make eligible surplus food affordable.
    - Help restaurants recover revenue.
    - Predict food demand using machine learning.
    - Connect customers with nearby restaurants.

    **Important:** Spoiled, expired or improperly stored food
    must never be listed on ResQFood.
    """)


# =========================================
# CONTACT
# =========================================

elif page == "Contact":

    st.title("📩 Contact Us")

    with st.form("contact_form"):

        name = st.text_input("Your Name")
        email = st.text_input("Email Address")
        message = st.text_area("Your Message")

        submitted = st.form_submit_button(
            "Send Message"
        )

        if submitted:

            if name.strip() and email.strip() and message.strip():

                st.success(
                    "Thank you for contacting ResQFood!"
                )

                st.caption(
                    "Demo form: messages are not saved yet."
                )

            else:

                st.error(
                    "Please fill in all fields."
                )


# =========================================
# FOOTER
# =========================================

st.divider()

st.markdown(
    "<center>🍱 ResQFood | Save Food. Save Money. 🌱</center>",
    unsafe_allow_html=True
)
