import streamlit as st
import json
import os
import jdatetime

# تنظیمات صفحه
st.set_page_config(page_title="اولویت من", layout="centered")

# بارگذاری داده‌ها
if os.path.exists("data.json"):
    with open("data.json", "r", encoding="utf-8") as f:
        tasks = json.load(f)
else:
    tasks = []

# تابع ذخیره‌سازی (چون لازم است – اجتناب‌ناپذیر)
def save():
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

# عنوان
st.markdown(
    "<h1 style='text-align:right; direction:rtl;'>🔻 اولویت من</h1>",
    unsafe_allow_html=True,
)

# ----- فرم افزودن کار -----
st.markdown("<h3 style='text-align:right; direction:rtl;'>➕ افزودن کار جدید</h3>", unsafe_allow_html=True)

title = st.text_input("عنوان کار:", key="title", help="مثال: مطالعه، پروژه، تمرین")

# تاریخ شمسی
col1, col2, col3 = st.columns(3)
with col1:
    year = st.number_input("سال", min_value=1400, max_value=1500, value=1403)
with col2:
    month = st.number_input("ماه", min_value=1, max_value=12, value=1)
with col3:
    day = st.number_input("روز", min_value=1, max_value=31, value=1)

# سختی و اهمیت
hard = st.slider("سختی کار", 1, 5, 3)
important = st.slider("اهمیت کار", 1, 5, 3)

if st.button("ثبت کار"):
    try:
        # تبدیل تاریخ شمسی به میلادی برای محاسبه
        jd = jdatetime.date(year, month, day)
        gy, gm, gd = jd.togregorian().year, jd.togregorian().month, jd.togregorian().day
        due = f"{gy}-{gm}-{gd}"

        score = (hard * 2) + (important * 3)

        tasks.append({
            "title": title,
            "hard": hard,
            "important": important,
            "due": due,
            "jdate": f"{year}/{month}/{day}",
            "score": score
        })

        save()
        st.success("کار با موفقیت اضافه شد!")
        st.experimental_rerun()

    except:
        st.error("❌ تاریخ نامعتبر است.")


# ----- نمایش لیست کارها -----
st.markdown("<h3 style='text-align:right; direction:rtl;'>📋 لیست کارها (مرتب شده بر اساس اولویت)</h3>",
            unsafe_allow_html=True)

# مرتب‌سازی
tasks_sorted = sorted(tasks, key=lambda x: x["score"], reverse=True)

remove_index = None

for i, t in enumerate(tasks_sorted):
    st.markdown(
        f"""
        <div style="border:1px solid #ccc; padding:10px; border-radius:8px; margin-bottom:10px; direction:rtl; text-align:right;">
            <b>عنوان:</b> {t['title']}<br>
            <b>تاریخ شمسی:</b> {t['jdate']}<br>
            <b>سختی:</b> {t['hard']} – <b>اهمیت:</b> {t['important']}<br>
            <b>امتیاز اولویت:</b> {t['score']}
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(f"❌ حذف این مورد", key=f"del{i}"):
        remove_index = i

# حذف واقعی
if remove_index is not None:
    real_index = tasks.index(tasks_sorted[remove_index])
    tasks.pop(real_index)
    save()
    st.success("✔ مورد با موفقیت حذف شد.")
    st.experimental_rerun()

