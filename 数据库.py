import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
from datetime import datetime

st.set_page_config(
    page_title="BMI健康管理助手",
    page_icon="❤️",
    layout="wide"
)

plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

def init_db():
    conn = sqlite3.connect('bmi_health.db')
    cursor = conn.cursor()

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS users
                   (
                       user_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       name
                       TEXT
                       NOT
                       NULL,
                       height
                       REAL
                       NOT
                       NULL,
                       gender
                       TEXT
                       NOT
                       NULL,
                       target_weight
                       REAL,
                       created_at
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP,
                       updated_at
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP
                   )
                   ''')

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS records
                   (
                       record_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       user_id
                       INTEGER
                       NOT
                       NULL,
                       weight
                       REAL
                       NOT
                       NULL,
                       bmi_value
                       REAL
                       NOT
                       NULL,
                       category
                       TEXT
                       NOT
                       NULL,
                       measured_at
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP,
                       FOREIGN
                       KEY
                   (
                       user_id
                   ) REFERENCES users
                   (
                       user_id
                   )
                       )
                   ''')

    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('bmi_health.db')
    conn.row_factory = sqlite3.Row  # 使查询结果可以通过列名访问
    return conn

def get_bmi_category(bmi):
    if bmi < 18.5:
        return "偏瘦"
    elif 18.5 <= bmi < 24:
        return "正常"
    elif 24 <= bmi < 28:
        return "超重"
    else:  # bmi >= 28
        return "肥胖"

def calculate_bmi(weight, height):
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)

def add_user(name, height, gender, target_weight):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, height, gender, target_weight) VALUES (?, ?, ?, ?)",
        (name, height, gender, target_weight)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id


def update_user(user_id, name, height, gender, target_weight):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET name = ?, height = ?, gender = ?, target_weight = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
        (name, height, gender, target_weight, user_id)
    )
    conn.commit()
    conn.close()


def get_user_by_name(name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
    user = cursor.fetchone()
    conn.close()
    return user

def get_all_users():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return users

def add_record(user_id, weight, bmi_value, category):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO records (user_id, weight, bmi_value, category) VALUES (?, ?, ?, ?)",
        (user_id, weight, bmi_value, category)
    )
    conn.commit()
    conn.close()

def get_user_records(user_id):
    conn = get_db_connection()
    records = conn.execute(
        "SELECT * FROM records WHERE user_id = ? ORDER BY measured_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return records

def delete_record(record_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM records WHERE record_id = ?", (record_id,))
    conn.commit()
    conn.close()

def update_record(record_id, weight, bmi_value, category):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE records SET weight = ?, bmi_value = ?, category = ? WHERE record_id = ?",
        (weight, bmi_value, category, record_id)
    )
    conn.commit()
    conn.close()

def generate_health_advice(gender, category, current_weight, target_weight=None):
    advice = []

    advice.append(f"根据您的BMI值，您当前的健康状况为：{category}")

    if category == "偏瘦":
        advice.append("建议增加富含蛋白质和健康脂肪的食物摄入。")
        advice.append("可以考虑进行力量训练，增加肌肉量。")
    elif category == "正常":
        advice.append("继续保持均衡饮食和规律运动。")
        advice.append("定期监测体重变化，保持健康的生活方式。")
    elif category == "超重":
        advice.append("尝试每天减少300-500卡路里的摄入。")
        advice.append("每周至少进行150分钟中等强度的有氧运动。")
    elif category == "肥胖":
        advice.append("建议咨询专业医生或营养师的意见。")
        advice.append("制定渐进式的减重计划，避免快速节食。")

    if target_weight and target_weight != current_weight:
        weight_diff = target_weight - current_weight
        direction = "增加" if weight_diff > 0 else "减轻"
        advice.append(f"您的目标是{direction}体重至{target_weight}kg，需要{abs(weight_diff):.1f}kg。")
        advice.append(f"建议以每周{direction}{0.5 if weight_diff > 0 else 0.5}kg的速度安全地达到目标。")

    return advice

def plot_bmi_history(records_df):
    if len(records_df) < 2:
        st.info("还没有足够的历史数据来生成趋势图。请在记录几次BMI后再查看。")
        return

    fig, ax1 = plt.subplots(figsize=(10, 6))

    color = 'tab:blue'
    ax1.set_xlabel('测量时间')
    ax1.set_ylabel('BMI值', color=color)
    ax1.plot(pd.to_datetime(records_df["measured_at"]), records_df["bmi_value"], 'o-', color=color)
    ax1.tick_params(axis='y', labelcolor=color)

    ax1.axhline(y=18.5, color='g', linestyle='--', alpha=0.5)
    ax1.axhline(y=24, color='y', linestyle='--', alpha=0.5)
    ax1.axhline(y=28, color='r', linestyle='--', alpha=0.5)

    ax2 = ax1.twinx()
    color = 'tab:red'
    ax2.set_ylabel('体重(kg)', color=color)
    ax2.plot(pd.to_datetime(records_df["measured_at"]), records_df["weight"], 's-', color=color)
    ax2.tick_params(axis='y', labelcolor=color)

    plt.title('BMI和体重趋势')

    st.pyplot(fig)

def main():
    init_db()

    st.title("❤️ BMI健康管理助手")
    st.markdown("帮助您追踪健康状况，保持理想体重")

    with st.sidebar.expander("👤 个人信息设置"):
        name = st.text_input("您的姓名", value="匿名用户")

        user = get_user_by_name(name)
        if user:
            default_height = user['height']
            default_gender = user['gender']
            default_target = user['target_weight']
            user_id = user['user_id']
        else:
            default_height = 170.0
            default_gender = "男"
            default_target = 60.0
            user_id = None

        height = st.number_input("您的身高 (cm)", min_value=50.0, max_value=250.0, value=default_height, step=0.1,
                                 format="%.1f")
        gender = st.selectbox("您的性别", ["男", "女"], index=0 if default_gender == "男" else 1)
        target_weight = st.number_input("您的目标体重 (kg)（可选）", min_value=20.0, max_value=200.0,
                                        value=default_target, step=0.1, format="%.1f")

        if st.button("💾 保存个人信息"):
            if user:
                update_user(user_id, name, height, gender, target_weight)
            else:
                user_id = add_user(name, height, gender, target_weight)
            st.success("个人信息已保存！")

    # 主要内容区
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 BMI计算")

        # 检查是否已设置身高
        if height <= 0:
            st.warning("请先在个人信息设置中输入您的身高")
        elif not user:
            st.warning("请先保存个人信息")
        else:
            weight = st.number_input("请输入您的体重 (kg)", min_value=20.0, max_value=200.0, value=60.0, step=0.1,
                                     format="%.1f")

            # 计算BMI
            bmi = calculate_bmi(weight, height)
            category = get_bmi_category(bmi)

            # 显示BMI结果
            st.info(f"您的BMI值为：**{bmi}**")

            # 根据BMI值显示不同颜色的结果
            if category == "偏瘦":
                st.warning(f"健康状况：{category}")
            elif category == "正常":
                st.success(f"健康状况：{category}")
            elif category == "超重":
                st.warning(f"健康状况：{category}")
            else:  # 肥胖
                st.error(f"健康状况：{category}")

            # 记录结果到数据库
            if st.button("📝 记录本次测量"):
                add_record(user_id, weight, bmi, category)
                st.success(f"已记录您的测量结果！")

    with col2:
        st.subheader("💡 健康建议")

        if height > 0 and user:
            # 计算当前BMI
            weight = st.session_state.get('current_weight', 60.0)
            bmi = calculate_bmi(weight, height)
            category = get_bmi_category(bmi)

            # 生成健康建议
            advice_list = generate_health_advice(gender, category, weight, target_weight)

            # 显示健康建议
            for advice in advice_list:
                st.write(f"- {advice}")

        # BMI参考标准
        with st.expander("📚 BMI参考标准"):
            bmi_data = {
                "分类": ["偏瘦", "正常", "超重", "肥胖"],
                "BMI范围": ["< 18.5", "18.5 - 23.9", "24.0 - 27.9", "≥ 28.0"],
                "健康风险": ["低（但可能表示营养不足）", "低", "增加", "高"]
            }
            st.table(pd.DataFrame(bmi_data))

    # 历史记录和趋势分析
    with st.expander("📈 历史记录与趋势分析"):
        if user:
            # 显示用户的历史记录
            records = get_user_records(user_id)

            if records:
                # 转换为DataFrame以便显示和处理
                records_df = pd.DataFrame(records, columns=["record_id", "user_id", "weight", "bmi_value", "category",
                                                            "measured_at"])

                # 显示记录表格
                st.write("您的历史BMI记录：")
                display_df = records_df[["measured_at", "weight", "bmi_value", "category"]].copy()
                display_df.columns = ["测量时间", "体重(kg)", "BMI值", "健康状况"]
                st.dataframe(display_df, use_container_width=True)

                # 绘制BMI趋势图
                plot_bmi_history(records_df)

                # 数据管理功能
                st.subheader("数据管理")

                # 删除记录
                if len(records) > 0:
                    record_to_delete = st.selectbox(
                        "选择要删除的记录",
                        [f"{record['measured_at']} - BMI: {record['bmi_value']}" for record in records],
                        key="delete_select"
                    )

                    if st.button("🗑️ 删除选中记录"):
                        # 获取要删除的记录ID
                        delete_index = [f"{record['measured_at']} - BMI: {record['bmi_value']}" for record in
                                        records].index(record_to_delete)
                        delete_record_id = records[delete_index]['record_id']
                        delete_record(delete_record_id)
                        st.success("记录已删除！")
                        st.experimental_rerun()

                # 提供数据下载功能
                csv = display_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="💾 下载历史数据",
                    data=csv,
                    file_name=f"{name}_bmi_history.csv",
                    mime='text/csv',
                    help="下载您的BMI历史数据为CSV文件"
                )
            else:
                st.info("暂无历史记录。记录几次BMI测量后即可查看历史趋势。")
        else:
            st.info("请先保存个人信息以查看历史记录")

    # 健康小贴士
    with st.expander("💖 健康小贴士"):
        tips = [
            "保持均衡饮食，摄入足够的蛋白质、碳水化合物和健康脂肪。",
            "每周至少进行150分钟中等强度的有氧运动，如快走、慢跑或游泳。",
            "保证充足的睡眠，成年人每天建议睡7-9小时。",
            "减少加工食品和高糖饮料的摄入。",
            "保持良好的心态，学会应对压力。",
            "定期体检，及时了解自己的健康状况。"
        ]

        for tip in tips:
            st.write(f"• {tip}")


# 运行应用
if __name__ == "__main__":
    main()