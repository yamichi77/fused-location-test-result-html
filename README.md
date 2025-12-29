# fused-location-output

GPSログ（`csv/t_move_log.csv`）とラベル情報（`csv/t_label.csv`）から、比較用の地図HTMLを2種類生成するスクリプトです。

## 必要環境
- Python 3.9+（目安）
- pip

## インストール
```bash
pip install -r requirements.txt
```

## 使い方
1. `csv/` に以下のCSVを配置します。
   - `csv/t_move_log.csv`
   - `csv/t_label.csv`
2. スクリプトを実行します。
```bash
python generate.py
```

## 出力
実行すると、`docs/` 配下に次のHTMLが生成されます。
- `gps_log_map_priority_3_4.html`  
  label id 3/4 を Priority 名で比較（`PRIORITY_HIGH_ACCURACY` / `PRIORITY_BALANCED_POWER_ACCURACY`）
- `gps_log_map_interval_3_5_6_7.html`  
  label id 3/5/6/7 をインターバル名（例: `30s`）で比較
- `gps_log_map_interval_8_9_10_11.html`  
  label id 8/9/10/11 をインターバル名（例: `10s`）で比較

## GitHub Pages で公開
1. 生成後に `docs/` がリポジトリに含まれていることを確認します。
2. GitHub のリポジトリ設定で Pages の公開元を `main` ブランチの `/docs` に設定します。

## 備考
- 位置精度が 60 未満のデータのみ描画されます。
- CSVのカラム構成は `generate.py` 内の参照列に合わせてください。
