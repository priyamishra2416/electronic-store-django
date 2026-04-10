# 🛒 Electronic Store (Django Project)

This is a full e-commerce website I built using Django as part of my learning and practice.

The idea was to create a real-world online shopping platform where users can browse products, add them to cart or wishlist, and complete orders using different payment methods.

---

## 🚀 What this project can do

* User can register and login
* Browse products by categories (phone, camera, etc.)
* Add products to cart
* Add products to wishlist
* Checkout using Razorpay or Cash on Delivery
* Orders get saved in database
* Admin can manage everything from dashboard

---

## 🛠 Tech I used

* Django (Python)
* HTML, CSS, JavaScript
* SQLite database
* Razorpay (for payments)

---

## 💡 How it works

User comes to the website → logs in → browses products → adds to cart → proceeds to checkout → chooses payment → order gets placed.

Admin can add products, categories, and see all orders from Django admin panel.

---

## ⚙️ What I improved

While building this project, I worked a lot on improving UI and fixing issues:

* Fixed product images (some were vertical, some horizontal → made them uniform)
* Improved product grid layout using CSS Grid
* Redesigned wishlist page UI
* Made pages more clean and aligned like real e-commerce websites

---

## 🐞 Problems I faced

* Category filter was not showing products
  → Fixed by correcting Django query (category id issue)

* UI looked broken initially
  → Rebuilt layout using proper spacing and structure

* Images were inconsistent
  → Fixed using `object-fit` and fixed height

---

## ▶️ Run this project

```bash id="3pfsl6"
git clone https://github.com/priyamishra2416/electronic-store-django.git
cd electronic-store-django
pip install -r requirements.txt
python manage.py runserver
```

---

## 📌 Future improvements

* Add product reviews and ratings
* Improve search functionality
* Make it live (deployment)

---

## 👨‍💻 About me

I built this project to improve my Django and full-stack development skills.

---

⭐ If you like this project, consider giving it a star!
