import pandas as pd
import streamlit as st

st.set_page_config(page_title="카카오엔터 작품 대시보드", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #F4F2FB 0%, #ECE8FA 100%);
    }
    h1 {
        color: #423E63;
        font-weight: 800;
        padding-bottom: 0.2rem;
    }
    h3 {
        color: #5A5478;
        font-weight: 700;
    }
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 4px 16px rgba(108, 99, 255, 0.12);
        border: 1px solid #E4DFF7;
    }
    div[data-testid="stMetricValue"] {
        color: #6C63FF;
    }
    div[data-testid="stDataFrame"] {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 0.5rem;
        box-shadow: 0 4px 16px rgba(108, 99, 255, 0.08);
    }
    section[data-testid="stSidebar"] {
        background: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

MASTER_KEY = "작품ID"
DEFAULT_MASTER_PATH = "더미데이터/카카오엔터_작품마스터.xlsx"
DEFAULT_METRIC_PATH = "더미데이터/카카오엔터_서비스지표.xlsx"


@st.cache_data
def load_excel(file) -> pd.DataFrame:
    return pd.read_excel(file)


def merge_data(master_df: pd.DataFrame, metric_df: pd.DataFrame) -> pd.DataFrame:
    return pd.merge(master_df, metric_df, on=MASTER_KEY, how="inner")


st.title("카카오엔터 작품 대시보드")
st.caption("작품마스터와 서비스지표 엑셀을 업로드하면 작품ID 기준으로 병합하여 보여줍니다.")

with st.sidebar:
    st.header("데이터 업로드")
    master_file = st.file_uploader("작품마스터 엑셀", type=["xlsx", "xls"])
    metric_file = st.file_uploader("서비스지표 엑셀", type=["xlsx", "xls"])

    use_sample = st.checkbox("샘플(더미) 데이터 사용", value=not (master_file and metric_file))

if use_sample:
    master_df = load_excel(DEFAULT_MASTER_PATH)
    metric_df = load_excel(DEFAULT_METRIC_PATH)
elif master_file and metric_file:
    master_df = load_excel(master_file)
    metric_df = load_excel(metric_file)
else:
    st.info("작품마스터와 서비스지표 엑셀 파일을 모두 업로드해주세요.")
    st.stop()

if MASTER_KEY not in master_df.columns or MASTER_KEY not in metric_df.columns:
    st.error(f"두 파일 모두 '{MASTER_KEY}' 컬럼이 있어야 병합할 수 있습니다.")
    st.stop()

df = merge_data(master_df, metric_df)

with st.sidebar:
    st.header("필터")
    genre_options = sorted(df["장르"].dropna().unique()) if "장르" in df else []
    platform_options = sorted(df["플랫폼"].dropna().unique()) if "플랫폼" in df else []

    selected_genres = st.multiselect("장르 선택", options=genre_options, default=genre_options)
    selected_platforms = st.multiselect("플랫폼 선택", options=platform_options, default=platform_options)

filtered = df.copy()
if genre_options:
    filtered = filtered[filtered["장르"].isin(selected_genres)]
if platform_options:
    filtered = filtered[filtered["플랫폼"].isin(selected_platforms)]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("작품 수", f"{filtered[MASTER_KEY].nunique():,}")
with col2:
    if "월매출(만원)" in filtered:
        st.metric("총 월매출", f"{filtered['월매출(만원)'].sum():,.0f} 만원")
with col3:
    if "평점" in filtered:
        st.metric("평균 평점", f"{filtered['평점'].mean():.2f}")
with col4:
    if "월간UV(명)" in filtered:
        st.metric("총 월간 UV", f"{filtered['월간UV(명)'].sum():,.0f} 명")

st.write("")

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("장르별 월매출 합계")
    if "장르" in filtered and "월매출(만원)" in filtered:
        genre_sales = (
            filtered.groupby("장르")["월매출(만원)"].sum().sort_values(ascending=False)
        )
        st.bar_chart(genre_sales, color="#6C63FF")

with col_b:
    st.subheader("플랫폼별 월매출 합계")
    if "플랫폼" in filtered and "월매출(만원)" in filtered:
        platform_sales = (
            filtered.groupby("플랫폼")["월매출(만원)"].sum().sort_values(ascending=False)
        )
        st.bar_chart(platform_sales, color="#6C63FF")

st.write("")

col_c, col_d = st.columns(2)
with col_c:
    st.subheader("작품별 평점 Top 10")
    if "평점" in filtered:
        top_rated = (
            filtered[["작품명", "평점", "월매출(만원)"]]
            .sort_values("평점", ascending=False)
            .head(10)
            .reset_index(drop=True)
        )
        st.dataframe(top_rated, use_container_width=True, hide_index=True)

with col_d:
    st.subheader("작품별 월매출 Top 10")
    if "월매출(만원)" in filtered:
        top_sales = (
            filtered[["작품명", "월매출(만원)", "월간UV(명)"]]
            .sort_values("월매출(만원)", ascending=False)
            .head(10)
            .reset_index(drop=True)
        )
        st.dataframe(top_sales, use_container_width=True, hide_index=True)

st.write("")
st.subheader("병합 데이터 전체보기")
st.dataframe(filtered.reset_index(drop=True), use_container_width=True, hide_index=True)
