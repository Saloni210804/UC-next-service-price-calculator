import streamlit as st
import pandas as pd

st.set_page_config(page_title="Next Service Pricing", layout="wide")
st.title("Next Service Pricing Calculator")

# -------------------------------
# CONFIG
# -------------------------------
SERVICE_TYPES = ["TPM", "Trident", "NOVA 1", "NOVA 2", "NOVA 3", "ROI"]

st.markdown("### Upload Service CSV Files")

all_dfs = []

# -------------------------------
# UPLOAD SERVICE FILES (MULTIPLE PER TYPE)
# -------------------------------
for service_type in SERVICE_TYPES:
    files = st.file_uploader(
        f"Upload CSV files for {service_type}",
        type=["csv"],
        accept_multiple_files=True,
        key=service_type
    )

    if files:
        for file in files:
            df = pd.read_csv(file)

            # Add TYPE column manually
            df["TYPE"] = service_type

            all_dfs.append(df)

st.markdown("---")
st.markdown("### Upload Pricing Mapping CSV")

mapping_file = st.file_uploader("Upload Mapping CSV", type=["csv"])

# -------------------------------
# PROCESSING
# -------------------------------
if all_dfs and mapping_file:

    # Merge all service files
    final_df = pd.concat(all_dfs, ignore_index=True)

    # Validate required columns
    required_cols = {"Identity", "REQ_COUNT", "HUB_NAME", "TYPE"}
    if not required_cols.issubset(final_df.columns):
        st.error("Service files must contain: Identity, REQ_COUNT, HUB_NAME")
        st.stop()

    # Compute Next Service
    final_df["Next Service"] = final_df["REQ_COUNT"] + 1

    # Read mapping file
    mapping_df = pd.read_csv(mapping_file)

    # Normalize TYPE (VERY IMPORTANT)
    final_df["TYPE"] = final_df["TYPE"].str.strip().str.upper()
    mapping_df["TYPE"] = mapping_df["TYPE"].str.strip().str.upper()

    # Pricing logic
    def find_price(row):
        match = mapping_df[
            (mapping_df["TYPE"] == row["TYPE"]) &
            (row["Next Service"] >= mapping_df["Min Service count"]) &
            (row["Next Service"] <= mapping_df["Max service count"])
        ]
        return match.iloc[0]["Price"] if not match.empty else None

    final_df["Next Pricing"] = final_df.apply(find_price, axis=1)

    # Final view
    output_df = final_df[
        ["TYPE", "Identity", "REQ_COUNT", "Next Service", "HUB_NAME", "Next Pricing"]
    ]

    st.success("Pricing calculated successfully")
    st.dataframe(output_df, use_container_width=True)

    # Download
    output_df.to_csv("final_next_pricing.csv", index=False)

    with open("final_next_pricing.csv", "rb") as f:
        st.download_button(
            "Download Final CSV",
            f,
            file_name="final_next_pricing.csv"
        )
