
import streamlit as st

from database.database import initialize_database
from database.auth import register_user, login_user, get_restaurant_details

from database.food import (
    add_food,
    get_restaurant_foods,
    update_food_availability,
    delete_food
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
# CUSTOM DESIGN
# =========================================

st.markdown("""
<style>

.stApp {
    background: #f5f9f5;
}

#MainMenu, footer {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #064e3b, #047857);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #064e3b, #059669, #34d399);
    padding: 40px;
    border-radius: 20px;
    color: white;
}

.hero h1 {
    color: white !important;
    font-size: 40px;
}

.hero p {
    color: white !important;
    font-size: 17px;
}

.section-title {
    color: #065f46;
    font-size: 27px;
    font-weight: 800;
    margin-top: 20px;
    margin-bottom: 15px;
}

.food-card {
    background: white;
    border: 1px solid #dcebe2;
    border-radius: 18px;
    padding: 20px;
    min-height: 210px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.05);
}

.food-card h3 {
    color: #064e3b !important;
}

.food-card p {
    color: #64748b !important;
}

.price {
    color: #059669;
    font-size: 25px;
    font-weight: bold;
}

.old-price {
    color: #94a3b8;
    text-decoration: line-through;
}

.stButton > button {
    background: #059669;
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 42px;
}

.stButton > button:hover {
    background: #047857;
    color: white;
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
        <p>Discover eligible surplus food from nearby restaurants
        at discounted prices.</p>
        <p>Together, let's build a world with less food waste.</p>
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
        st.info("🏪 **For Restaurants**\n\nSell eligible surplus food and recover revenue.")

    with f2:
        st.info("🛒 **For Customers**\n\nDiscover delicious food at discounted prices.")

    with f3:
        st.info("🤖 **AI Powered**\n\nPredict demand and manage food inventory.")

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
        if st.button("🛒 Customer Register", use_container_width=True):
            st.session_state.page = "Customer Register"
            st.rerun()

    with b:
        if st.button("🏪 Restaurant Register", use_container_width=True):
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

            if not all([name.strip(), email.strip(), password, confirm]):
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
                    st.info("Now go to Customer Login to access your account.")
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
                    st.info("Now go to Restaurant Login to access your account.")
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

    st.write("Your customer account is working successfully.")

    st.subheader("Your Food Marketplace")

    st.info(
        "In the next step, we will connect this dashboard "
        "to actual food listings from the database."
    )


# =========================================
# RESTAURANT DASHBOARD
# =========================================


# =========================================
# RESTAURANT DASHBOARD
# =========================================

elif page == "Restaurant Dashboard":

    from datetime import datetime, timedelta

    user = st.session_state.user

    st.title("🏪 Restaurant Dashboard")
    st.success("Welcome, " + user["name"] + "!")

    restaurant = get_restaurant_details(user["user_id"])

    if not restaurant:
        st.error("Restaurant details could not be found.")

    else:
        restaurant_id = restaurant["restaurant_id"]

        st.subheader(restaurant["restaurant_name"])
        st.write("📍 " + restaurant["address"])

        if restaurant["phone"]:
            st.write("📞 " + restaurant["phone"])

        st.divider()

        # -------------------------------------
        # DASHBOARD TABS
        # -------------------------------------

        add_tab, manage_tab = st.tabs([
            "➕ Add Food",
            "📦 Manage Food"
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

                    deadline = datetime.fromisoformat(
                        food["consume_by"]
                    )

                    is_expired = deadline <= datetime.now()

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
                                "**Category:** " + food["category"]
                            )

                            st.write(
                                "**Price:** ₹"
                                + str(food["discounted_price"])
                                + " (Original: ₹"
                                + str(food["original_price"])
                                + ")"
                            )

                            st.write(
                                "**Quantity:** "
                                + str(food["available_quantity"])
                            )

                            st.write(
                                "**Consume by:** "
                                + deadline.strftime("%d-%m-%Y %I:%M %p")
                            )

                            if is_expired:
                                st.error("Expired deadline – unavailable")

                            elif not food["safety_verified"]:
                                st.warning(
                                    "Safety confirmation missing – unavailable"
                                )

                            elif food["available_quantity"] <= 0:
                                st.warning("Out of stock")

                            elif is_active:
                                st.success("Available for marketplace")

                            else:
                                st.info("Currently unavailable")

                        with col2:

                            st.write("**Listing controls**")

                            if food["is_available"] == 1:

                                if st.button(
                                    "Mark Unavailable",
                                    key="off_" + str(food["food_id"])
                                ):

                                    update_food_availability(
                                        food["food_id"],
                                        restaurant_id,
                                        False
                                    )

                                    st.rerun()

                            else:

                                can_reactivate = (
                                    food["safety_verified"] == 1
                                    and not is_expired
                                    and food["available_quantity"] > 0
                                )

                                if can_reactivate:

                                    if st.button(
                                        "Make Available",
                                        key="on_" + str(food["food_id"])
                                    ):

                                        update_food_availability(
                                            food["food_id"],
                                            restaurant_id,
                                            True
                                        )

                                        st.rerun()

                                else:
                                    st.caption(
                                        "Cannot reactivate this listing."
                                    )

                            if st.button(
                                "Delete Listing",
                                key="delete_" + str(food["food_id"])
                            ):

                                delete_food(
                                    food["food_id"],
                                    restaurant_id
                                )

                                st.rerun()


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

        submitted = st.form_submit_button("Send Message")

        if submitted:

            if name.strip() and email.strip() and message.strip():
                st.success("Thank you for contacting ResQFood!")
                st.caption("Demo form: messages are not saved yet.")

            else:
                st.error("Please fill in all fields.")


# =========================================
# FOOTER
# =========================================

st.divider()

st.markdown(
    "<center>🍱 ResQFood | Save Food. Save Money. 🌱</center>",
    unsafe_allow_html=True
)
