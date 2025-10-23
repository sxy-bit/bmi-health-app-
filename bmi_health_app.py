import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

st.set_page_config(
    page_title="BMI健康管理助手",
    page_icon="[表情]",
    layout="wide"
)

plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
USER_DATA_PATH = DATA_DIR / "user_data.csv"
HISTORY_PATH = DATA_DIR / "history.csv"

DATA_DIR.mkdir(parents=True, exist_ok=True)

def get_bmi_category(bmi):
    if bmi < 18.5:
        return "偏瘦", "建议适当增加营养摄入，保持均衡饮食。"
    elif 18.5 <= bmi < 24:
        return "正常", "很棒！请继续保持健康的生活方式。"
    elif 24 <= bmi < 28:
        return "超重", "建议控制饮食，增加运动量，逐步减轻体重。"
    else:
        return "肥胖", "建议咨询医生或营养师，制定科学的减重计划。"

def load_user_data():
    if USER_DATA_PATH.exists():
        try:
            return pd.read_csv(USER_DATA_PATH)
        except:
            return pd.DataFrame(columns=["name", "height", "gender", "target_weight"])
    else:
        return pd.DataFrame(columns=["name", "height", "gender", "target_weight"])

def save_user_data(df):
    df.to_csv(USER_DATA_PATH, index=False)

def load_history():
    if HISTORY_PATH.exists():
        try:
            return pd.read_csv(HISTORY_PATH)
        except:
            return pd.DataFrame(columns=["date", "name", "weight", "bmi", "category"])
    else:
        return pd.DataFrame(columns=["date", "name", "weight", "bmi", "category"])

def save_history(df):
    df.to_csv(HISTORY_PATH, index=False)

def calculate_bmi(weight, height):
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)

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
        advice.append(f"您的目标是{direction}体重至{target_weight}kg，需要{abs(weight_diff)}kg。")
        advice.append(f"建议以每周{direction}{0.5 if weight_diff > 0 else 0.5}kg的速度安全地达到目标。")

    return advice

def plot_bmi_history(history_df, name):
    user_history = history_df[history_df["name"] == name].sort_values("date")

    if len(user_history) < 2:
        st.info("还没有足够的历史数据来生成趋势图。请在记录几次BMI后再查看。")
        return

    fig, ax1 = plt.subplots(figsize=(10, 6))

    color = 'tab:blue'
    ax1.set_xlabel('日期')
    ax1.set_ylabel('BMI值', color=color)
    ax1.plot(pd.to_datetime(user_history["date"]), user_history["bmi"], 'o-', color=color)
    ax1.tick_params(axis='y', labelcolor=color)

    ax1.axhline(y=18.5, color='g', linestyle='--', alpha=0.5)
    ax1.axhline(y=24, color='y', linestyle='--', alpha=0.5)
    ax1.axhline(y=28, color='r', linestyle='--', alpha=0.5)

    ax2 = ax1.twinx()
    color = 'tab:red'
    ax2.set_ylabel('体重(kg)', color=color)
    ax2.plot(pd.to_datetime(user_history["date"]), user_history["weight"], 's-', color=color)
    ax2.tick_params(axis='y', labelcolor=color)

    plt.title(f'{name}的BMI和体重趋势')

    st.pyplot(fig)

def main():
    st.title("[表情] BMI健康管理助手")
    st.markdown("帮助您追踪健康状况，保持理想体重")

    user_data = load_user_data()
    history = load_history()

    with st.sidebar.expander("[表情] 个人信息设置"):
        name = st.text_input("您的姓名", value="匿名用户")

        if not user_data.empty and name in user_data["name"].values:
            user_row = user_data[user_data["name"] == name].iloc[0]
            default_height = user_row["height"]
            default_gender = user_row["gender"]
            default_target = user_row["target_weight"]
        else:
            default_height = 170
            default_gender = "男"
            default_target = None

        height = st.number_input("您的身高 (cm)", min_value=50, max_value=250, value=default_height)
        gender = st.selectbox("您的性别", ["男", "女"], index=0 if default_gender == "男" else 1)
        target_weight = st.number_input("您的目标体重 (kg)（可选）", min_value=20.0, max_value=200.0,
                                        value=default_target if default_target else 60.0, step=0.1, format="%.1f")

        if st.button("[表情] 保存个人信息"):
            if not user_data.empty and name in user_data["name"].values:
                user_data.loc[user_data["name"] == name, ["height", "gender", "target_weight"]] = [height, gender,
                                                                                                   target_weight]
            else:
                new_user = pd.DataFrame([[name, height, gender, target_weight]],
                                        columns=["name", "height", "gender", "target_weight"])
                user_data = pd.concat([user_data, new_user], ignore_index=True)

            save_user_data(user_data)
            st.success("个人信息已保存！")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("[表情] BMI计算")

        if height <= 0:
            st.warning("请先在个人信息设置中输入您的身高")
        else:
            weight = st.number_input("请输入您的体重 (kg)", min_value=20.0, max_value=200.0, value=60.0, step=0.1,
                                     format="%.1f")

            bmi = calculate_bmi(weight, height)
            category, basic_advice = get_bmi_category(bmi)

            st.info(f"您的BMI值为：**{bmi}**")
            if category == "偏瘦":
                st.warning(f"健康状况：{category}")
            elif category == "正常":
                st.success(f"健康状况：{category}")
            elif category == "超重":
                st.warning(f"健康状况：{category}")
            else:
                st.error(f"健康状况：{category}")

            if st.button("[表情] 记录本次测量"):

                today = datetime.now().strftime("%Y-%m-%d")
                new_record = pd.DataFrame([[today, name, weight, bmi, category]],
                                          columns=["date", "name", "weight", "bmi", "category"])

                history = pd.concat([history, new_record], ignore_index=True)
                save_history(history)

                st.success(f"已记录您在{today}的测量结果！")

    with col2:
        st.subheader("[表情] 健康建议")

        if height > 0:
            advice_list = generate_health_advice(gender, category, weight, target_weight)

            for advice in advice_list:
                st.write(f"- {advice}")

        with st.expander("[表情] BMI参考标准"):
            bmi_data = {
                "分类": ["偏瘦", "正常", "超重", "肥胖"],
                "BMI范围": ["< 18.5", "18.5 - 23.9", "24.0 - 27.9", "≥ 28.0"],
                "健康风险": ["低（但可能表示营养不足）", "低", "增加", "高"]
            }
            st.table(pd.DataFrame(bmi_data))

    with st.expander("[表情] 历史记录与趋势分析"):

        user_history = history[history["name"] == name].sort_values("date", ascending=False)

        if not user_history.empty:
            st.write("您的历史BMI记录：")
            st.dataframe(user_history[["date", "weight", "bmi", "category"]], use_container_width=True)

            plot_bmi_history(history, name)

            csv = user_history.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="[表情] 下载历史数据",
                data=csv,
                file_name=f"{name}_bmi_history.csv",
                mime='text/csv',
                help="下载您的BMI历史数据为CSV文件"
            )
        else:
            st.info("暂无历史记录。记录几次BMI测量后即可查看历史趋势。")

    with st.expander("[表情] 健康小贴士"):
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

if __name__ == "__main__":
    main()
