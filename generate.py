import os

import folium
import pandas as pd
from folium.plugins import AntPath

# CSVファイルのパス
csv_dir = "csv"
move_log_path = os.path.join(csv_dir, "t_move_log.csv")
label_path = os.path.join(csv_dir, "t_label.csv")

# CSVファイルの読み込み
try:
    # スクリプトの場所を基準にパスを解決
    script_dir = os.path.dirname(__file__) if "__file__" in locals() else os.getcwd()
    move_log_df = pd.read_csv(os.path.join(script_dir, move_log_path))
    label_df = pd.read_csv(os.path.join(script_dir, label_path))
except FileNotFoundError as e:
    print(
        f"エラー: {e}. CSVファイル ('t_move_log.csv', 't_label.csv') が 'csv' ディレクトリに存在することを確認してください。"
    )
    exit()
except Exception as e:
    print(f"CSVファイルの読み込み中にエラーが発生しました: {e}")
    exit()

# label_dfのカラム名を変更して結合しやすくする
label_df = label_df.rename(columns={"id": "label_id"})

# データフレームの結合
merged_df = pd.merge(move_log_df, label_df, on="label_id", how="left")

# seq_timeをdatetime型に変換（エラーは無視）
merged_df["seq_time"] = pd.to_datetime(
    merged_df["seq_time"], format="%Y%m%d%H%M%S", errors="coerce"
)

# 不正な日付データを削除
merged_df = merged_df.dropna(subset=["seq_time"])

# accuracyが60以上のデータをフィルタリング
merged_df = merged_df[merged_df["accuracy"] < 60]

# Priority表示名のマッピング
priority_name_map = {
    100: "PRIORITY_HIGH_ACCURACY",
    102: "PRIORITY_BALANCED_POWER_ACCURACY",
}
merged_df["priority_name"] = merged_df["priority"].map(priority_name_map)
merged_df["priority_name"] = merged_df["priority_name"].fillna(
    merged_df["priority"].astype(str)
)

# label_idごとに色を割り当てるための準備
unique_labels = sorted(merged_df["label_id"].unique())  # ラベルIDでソートして色を固定
colors = [
    "red",
    "blue",
    "green",
    "purple",
    "orange",
    "darkred",
    "lightred",
    "beige",
    "darkblue",
    "darkgreen",
    "cadetblue",
    "darkpurple",
    "white",
    "pink",
    "lightblue",
    "lightgreen",
    "gray",
    "black",
    "lightgray",
]
label_colors = {label: colors[i % len(colors)] for i, label in enumerate(unique_labels)}


def build_map(filtered_df, output_filename, group_name_fn):
    if filtered_df.empty:
        print(f"ログデータが空です。地図を生成できません: {output_filename}")
        return

    output_dir = os.path.join(script_dir, "docs")
    os.makedirs(output_dir, exist_ok=True)

    start_lat = filtered_df["latitude"].iloc[0]
    start_lon = filtered_df["longitude"].iloc[0]
    m = folium.Map(location=[start_lat, start_lon], zoom_start=15)

    feature_groups = {}
    for label_id, group in filtered_df.groupby("label_id"):
        group_name = group_name_fn(group)
        if group_name not in feature_groups:
            feature_groups[group_name] = folium.FeatureGroup(name=group_name, show=True)

        points = group[["latitude", "longitude"]].values.tolist()
        color = label_colors.get(label_id, "gray")

        for _, row in group.iterrows():
            popup_html = (
                f"Time: {row['seq_time']}<br>"
                f"Label: {row['label_id']}<br>"
                f"Lat: {row['latitude']}<br>"
                f"Lon: {row['longitude']}<br>"
                f"Accuracy: {row['accuracy']}<br>"
                f"Interval: {row['interval']}<br>"
                f"Priority: {row['priority_name']}"
            )
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=5,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.6,
                popup=popup_html,
            ).add_to(feature_groups[group_name])

        if len(points) > 1:
            AntPath(
                locations=points,
                color=color,
                weight=3,
                delay=800,
                dash_array=[10, 20],
                popup=f"Label ID: {label_id}",
            ).add_to(feature_groups[group_name])

    for fg in feature_groups.values():
        fg.add_to(m)

    folium.LayerControl().add_to(m)

    output_path = os.path.join(output_dir, output_filename)
    try:
        m.save(output_path)
        print(f"地図が '{output_path}' として保存されました。")
    except Exception as e:
        print(f"地図の保存中にエラーが発生しました: {e}")


# 1) labelのid 3、4を比較（Priority名で表示）
priority_label_ids = [3, 4]
priority_df = merged_df[merged_df["label_id"].isin(priority_label_ids)]


def priority_group_name(group):
    return group["priority_name"].iloc[0]


build_map(
    priority_df,
    "gps_log_map_priority_3_4.html",
    priority_group_name,
)

# 2) labelのid 3、5、6、7で比較（Interval名で表示）
interval_label_ids = [3, 5, 6, 7]
interval_df = merged_df[merged_df["label_id"].isin(interval_label_ids)]


def interval_group_name(group):
    interval = group["interval"].iloc[0]
    return f"{interval}s"


build_map(
    interval_df,
    "gps_log_map_interval_3_5_6_7.html",
    interval_group_name,
)

# 3) labelのid 8、9、10、11で比較（Interval名で表示）
interval_label_ids_8_11 = [8, 9, 10, 11]
interval_df_8_11 = merged_df[merged_df["label_id"].isin(interval_label_ids_8_11)]

build_map(
    interval_df_8_11,
    "gps_log_map_interval_8_9_10_11.html",
    interval_group_name,
)
