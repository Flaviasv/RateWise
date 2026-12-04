import math
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from calculator import calculate_total, calculate_per_person, apply_discount, calculate_after_costs
from database import save_quote, load_quotes, load_settings

DROPIN_MARKUP = 40  # percent markup for drop-in classes

values = {}


def calculate():
    hourly_rate = float(entry_rate.get())
    hours_per_class = float(entry_hours.get())
    if class_mode.get() == "single":
        classes_per_week = 1
        weeks = 1
    else:
        classes_per_week = float(entry_classes.get())
        weeks = float(entry_weeks.get())
    rent = float(entry_rent.get())
    commute = float(entry_commute.get())
    num_people = int(entry_people.get())
    discount = float(entry_discount.get() or 0)

    num_classes = classes_per_week * weeks
    if rent_type.get() == "per class":
        rent = rent * num_classes
    if commute_type.get() == "per class":
        commute = commute * num_classes

    total = calculate_total(hourly_rate, hours_per_class, classes_per_week, weeks, rent, commute)
    per_person = calculate_per_person(total, num_people)
    discounted = apply_discount(total, discount)
    discounted_per_person = calculate_per_person(discounted, num_people)
    earnings_before = calculate_after_costs(total, rent, commute)
    earnings_after = calculate_after_costs(discounted, rent, commute)

    values["total"] = total
    values["per_person"] = per_person
    values["discounted"] = discounted
    values["discounted_per_person"] = discounted_per_person
    values["earnings_before"] = earnings_before
    values["earnings_after"] = earnings_after

    if discount > 0:
        view_mode.set("After discount")
    else:
        view_mode.set("Before discount")

    if class_mode.get() == "course" and class_type.get() == "Group":
        drop_in = (total / num_people / num_classes) * (1 + DROPIN_MARKUP / 100)
        result_dropin.set(f"${math.ceil(drop_in)}")
    else:
        result_dropin.set("N/A")

    update_results()


def update_results():
    if not values:
        return
    if view_mode.get() == "After discount":
        result_total.set(f"${values['discounted']:.2f}")
        result_per_person.set(f"${values['discounted_per_person']:.2f}")
        result_earnings.set(f"${values['earnings_after']:.2f}")
    else:
        result_total.set(f"${values['total']:.2f}")
        result_per_person.set(f"${values['per_person']:.2f}")
        result_earnings.set(f"${values['earnings_before']:.2f}")


def save():
    class_type_value = class_type.get()
    hourly_rate = float(entry_rate.get())
    hours_per_class = float(entry_hours.get())
    if class_mode.get() == "single":
        classes_per_week = 1
        weeks = 1
    else:
        classes_per_week = float(entry_classes.get())
        weeks = float(entry_weeks.get())
    rent = float(entry_rent.get())
    commute = float(entry_commute.get())
    num_people = int(entry_people.get())
    discount = float(entry_discount.get() or 0)

    num_classes = classes_per_week * weeks
    if rent_type.get() == "per class":
        rent = rent * num_classes
    if commute_type.get() == "per class":
        commute = commute * num_classes

    total = calculate_total(hourly_rate, hours_per_class, classes_per_week, weeks, rent, commute)
    per_person = calculate_per_person(total, num_people)
    discounted = apply_discount(total, discount)
    earnings_after = calculate_after_costs(discounted, rent, commute)

    save_quote(class_type_value, num_people, weeks, classes_per_week, hours_per_class,
               rent, commute, hourly_rate, discount, total, per_person, earnings_after)

    messagebox.showinfo("RateWise", "Quote saved!")


def view_history():
    quotes = load_quotes()
    if not quotes:
        messagebox.showinfo("RateWise", "No quotes saved yet.")
        return
    history = tk.Toplevel(root)
    history.title("Saved Quotes")
    history.geometry("450x550")
    text = tk.Text(history, wrap="word")
    text.pack(fill="both", expand=True, padx=10, pady=10)
    for q in quotes:
        class_type, num_people, weeks, classes_per_week, hours_per_class, rent, commute, hourly_rate, discount, total_price, price_per_person, amount_after_costs = q
        discounted = total_price * (1 - discount / 100)
        discounted_per_person = discounted / num_people
        earnings_before = total_price - rent - commute
        earnings_after = discounted - rent - commute
        text.insert(tk.END,
            f"Class type: {class_type}\n"
            f"People: {num_people}\n"
            f"Classes per week: {classes_per_week:g}\n"
            f"Weeks: {weeks:g}\n"
            f"Hours per class: {hours_per_class:g}\n"
            f"Hourly rate: ${hourly_rate:.2f}\n"
            f"Rent: ${rent:.2f}\n"
            f"Commute: ${commute:.2f}\n"
            f"Discount: {discount:g}%\n\n"
            f"Before discount:\n"
            f"  Total: ${total_price:.2f}\n"
            f"  Per person: ${price_per_person:.2f}\n"
            f"  Earnings: ${earnings_before:.2f}\n\n"
            f"After discount:\n"
            f"  Total: ${discounted:.2f}\n"
            f"  Per person: ${discounted_per_person:.2f}\n"
            f"  Earnings: ${earnings_after:.2f}\n"
            f"{'-' * 30}\n\n")
    text.config(state="disabled")


def show_instructions():
    messagebox.showinfo("RateWise",
        "How to use RateWise:\n\n"
        "1. Choose the class type.\n"
        "2. Choose Single Class (one session) or Course (multiple weeks).\n"
        "3. For a Course, fill in classes per week and weeks.\n"
        "4. Enter the number of people and hours per class.\n"
        "5. Enter your hourly rate.\n"
        "6. Enter rent and commute. For each, pick \"per class\" to have the app multiply it by the number of classes, or \"total\" to use the amount as-is.\n"
        "7. Optionally enter a discount percentage.\n"
        "8. Click Calculate to see the prices.\n"
        "9. Use the \"Show\" dropdown to switch between before and after discount.\n"
        "10. For a Group course, a drop-in price is suggested.\n"
        "11. Click Save Quote to store the quote.\n"
        "12. Click View History to review saved quotes.\n"
        "13. Click Reset to clear all the fields.\n\n"
        "Note: fill in every field before clicking Calculate. You can leave the discount blank for no discount.")


def update_mode():
    if class_mode.get() == "single":
        entry_classes.config(state="disabled")
        entry_weeks.config(state="disabled")
        rent_type.set("total")
        commute_type.set("total")
        rent_type.config(state="disabled")
        commute_type.config(state="disabled")
    else:
        entry_classes.config(state="normal")
        entry_weeks.config(state="normal")
        rent_type.config(state="normal")
        commute_type.config(state="normal")


def reset():
    class_type.set("Private")
    for entry in (entry_people, entry_classes, entry_weeks, entry_hours, entry_discount):
        entry.delete(0, tk.END)
        entry.insert(0, "0")
    for entry in (entry_rate, entry_rent, entry_commute):
        entry.delete(0, tk.END)
        entry.insert(0, "0.0")
    class_mode.set("course")
    update_mode()
    rent_type.set("total")
    commute_type.set("total")
    values.clear()
    view_mode.set("Before discount")
    result_total.set("")
    result_per_person.set("")
    result_earnings.set("")
    result_dropin.set("")


def add_placeholder(entry, text):
    entry.insert(0, text)
    def clear(event):
        if entry.get() == text:
            entry.delete(0, tk.END)
    def restore(event):
        if entry.get() == "":
            entry.insert(0, text)
    entry.bind("<FocusIn>", clear)
    entry.bind("<FocusOut>", restore)


root = tk.Tk()
root.title("RateWise")
root.geometry("565x565")

# Class type (dropdown)
tk.Label(root, text="Class type").grid(row=0, column=0, sticky="w", padx=10, pady=5)
class_type = ttk.Combobox(root, values=["Private", "Group", "Corporate"], state="readonly")
class_type.set("Private")
class_type.grid(row=0, column=1, sticky="w", padx=10, pady=5)

# Number of people
tk.Label(root, text="Number of people").grid(row=1, column=0, sticky="w", padx=10, pady=5)
entry_people = tk.Entry(root)
entry_people.grid(row=1, column=1, sticky="w", padx=10, pady=5)

# Classes per week
tk.Label(root, text="Classes per week").grid(row=2, column=0, sticky="w", padx=10, pady=5)
entry_classes = tk.Entry(root)
entry_classes.grid(row=2, column=1, sticky="w", padx=10, pady=5)

# Weeks
tk.Label(root, text="Weeks").grid(row=3, column=0, sticky="w", padx=10, pady=5)
entry_weeks = tk.Entry(root)
entry_weeks.grid(row=3, column=1, sticky="w", padx=10, pady=5)

# Hours per class
tk.Label(root, text="Hours per class").grid(row=4, column=0, sticky="w", padx=10, pady=5)
entry_hours = tk.Entry(root)
entry_hours.grid(row=4, column=1, sticky="w", padx=10, pady=5)

# Hourly rate
tk.Label(root, text="Hourly rate").grid(row=5, column=0, sticky="w", padx=10, pady=5)
entry_rate = tk.Entry(root)
entry_rate.grid(row=5, column=1, sticky="w", padx=10, pady=5)

# Rent / studio fee
tk.Label(root, text="Rent / studio fee").grid(row=6, column=0, sticky="w", padx=10, pady=5)
entry_rent = tk.Entry(root)
entry_rent.grid(row=6, column=1, sticky="w", padx=10, pady=5)
rent_type = ttk.Combobox(root, values=["per class", "total"], state="readonly", width=10)
rent_type.set("total")
rent_type.grid(row=6, column=2, sticky="w", padx=10, pady=5)

# Commute
tk.Label(root, text="Commute").grid(row=7, column=0, sticky="w", padx=10, pady=5)
entry_commute = tk.Entry(root)
entry_commute.grid(row=7, column=1, sticky="w", padx=10, pady=5)
commute_type = ttk.Combobox(root, values=["per class", "total"], state="readonly", width=10)
commute_type.set("total")
commute_type.grid(row=7, column=2, sticky="w", padx=10, pady=5)

# Discount (%)
tk.Label(root, text="Discount (%)").grid(row=8, column=0, sticky="w", padx=10, pady=5)
entry_discount = tk.Entry(root)
entry_discount.grid(row=8, column=1, sticky="w", padx=10, pady=5)

# Pre-fill every field (clears when clicked)
defaults = load_settings()
add_placeholder(entry_people, "0")
add_placeholder(entry_classes, "0")
add_placeholder(entry_weeks, "0")
add_placeholder(entry_hours, "0")
add_placeholder(entry_rate, f"{defaults[0]:.1f}")
add_placeholder(entry_rent, f"{defaults[1]:.1f}")
add_placeholder(entry_commute, f"{defaults[2]:.1f}")
add_placeholder(entry_discount, "0")

tk.Button(root, text="Calculate", command=calculate).grid(row=9, column=0, columnspan=2, pady=10)

# Show before/after discount
tk.Label(root, text="Show:").grid(row=10, column=0, sticky="w", padx=10, pady=5)
view_mode = ttk.Combobox(root, values=["Before discount", "After discount"], state="readonly", width=15)
view_mode.set("Before discount")
view_mode.bind("<<ComboboxSelected>>", lambda e: update_results())
view_mode.grid(row=10, column=1, sticky="w", padx=10, pady=5)

result_total = tk.StringVar()
result_per_person = tk.StringVar()
result_earnings = tk.StringVar()
result_dropin = tk.StringVar()

tk.Label(root, text="Total price:").grid(row=11, column=0, sticky="w", padx=10, pady=5)
tk.Label(root, textvariable=result_total).grid(row=11, column=1, sticky="w", padx=10, pady=5)

tk.Label(root, text="Price per person:").grid(row=12, column=0, sticky="w", padx=10, pady=5)
tk.Label(root, textvariable=result_per_person).grid(row=12, column=1, sticky="w", padx=10, pady=5)

tk.Label(root, text="Your earnings:").grid(row=13, column=0, sticky="w", padx=10, pady=5)
tk.Label(root, textvariable=result_earnings).grid(row=13, column=1, sticky="w", padx=10, pady=5)

tk.Label(root, text="Drop-in price:").grid(row=14, column=0, sticky="w", padx=10, pady=5)
tk.Label(root, textvariable=result_dropin).grid(row=14, column=1, sticky="w", padx=10, pady=5)

button_frame = tk.Frame(root)
button_frame.grid(row=15, column=0, columnspan=4, pady=10)
tk.Button(button_frame, text="Save Quote", command=save).pack(side="left", padx=5)
tk.Button(button_frame, text="View History", command=view_history).pack(side="left", padx=5)
tk.Button(button_frame, text="Instructions", command=show_instructions).pack(side="left", padx=5)
tk.Button(button_frame, text="Reset", command=reset).pack(side="left", padx=5)

class_mode = tk.StringVar(value="course")
tk.Radiobutton(root, text="Single Class", variable=class_mode, value="single", command=update_mode).grid(row=16, column=0, sticky="w", padx=10, pady=5)
tk.Radiobutton(root, text="Course", variable=class_mode, value="course", command=update_mode).grid(row=16, column=1, sticky="w", padx=10, pady=5)

root.mainloop()