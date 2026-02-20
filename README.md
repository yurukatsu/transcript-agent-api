# Transcript Agent

## セットアップ

### 依存関係のインストール

```bash
uv sync
```

### 本番環境と同様のDBを構築する

MongoDB に3つのコレクションを持つデータベースを作成します。

| コレクション | 説明 |
|-------------|------|
| headlines | イベントのメタデータ |
| transcripts | イベントのトランスクリプト本文 |
| securities | 証券コード (RIC, ISIN) や業種コード (GICS, NAICS) |

#### 1. MongoDB を起動

```bash
docker compose up -d
```

#### 2. データを投入

```bash
cd scripts && uv run create_db.py
```

`data/raw/` 配下の全イベントデータが MongoDB に投入されます。
スクリプトは upsert で動作するため、再実行しても問題ありません。

#### 3. インデックスを作成

```bash
cd scripts && uv run python create_indexes.py
```

検索用の Text Index とフィルタ用のインデックスが作成されます。

| コレクション | インデックス | 用途 |
|-------------|-------------|------|
| transcripts | transcript_text_search | キーワード検索 |
| headlines | headline_text_search | イベント名検索 |
| headlines | headline_end_datetime | 日付フィルタ |
| securities | security_sector_country | セクター/国フィルタ |
| securities | security_ric, security_isin, security_bbgticker | 証券コードフィルタ |

既存インデックスの確認:

```bash
cd scripts && uv run python create_indexes.py --show
```

#### 4. 確認

```bash
docker exec mongodb mongosh -u root -p password --quiet --eval '
db = db.getSiblingDB("lsegkd");
print("headlines:", db.headlines.countDocuments({}));
print("transcripts:", db.transcripts.countDocuments({}));
print("securities:", db.securities.countDocuments({}));
'
```

### MongoDB の停止

```bash
docker compose down
```

データは `../mongodb/` に永続化されます。

## 環境変数

`.env` ファイルで設定可能な変数:

| 変数名 | デフォルト値 | 説明 |
|--------|-------------|------|
| MONGO_BIND_IP | localhost | MongoDBホスト |
| MONGO_PORT | 27017 | MongoDBポート |
| MONGO_INITDB_ROOT_USERNAME | root | MongoDBユーザー名 |
| MONGO_INITDB_ROOT_PASSWORD | password | MongoDBパスワード |
| MONGO_DB_NAME | lsegkd | データベース名 |
| MONGO_COLECTION_NAME_HEADLINES | headlines | headlinesコレクション名 |
| MONGO_COLECTION_NAME_TRANSCRIPTS | transcripts | transcriptsコレクション名 |
| MONGO_COLECTION_NAME_SECURITIES | securities | securitiesコレクション名 |

## API / MCP Server

### REST API

```bash
uv run transcript-api
```

API は http://localhost:8000 で起動します。

**エンドポイント:**

| Method | Path | 説明 |
|--------|------|------|
| GET | `/health` | ヘルスチェック |
| GET | `/api/v1/search` | トランスクリプト検索 |
| GET | `/api/v1/search/count` | 検索結果件数 |
| GET | `/api/v1/transcripts/{event_id}` | トランスクリプト詳細取得 |
| GET | `/api/v1/transcripts/company/events` | 企業のイベント一覧 |

**検索例:**

```bash
# キーワード検索
curl "http://localhost:8000/api/v1/search?query=inflation&limit=10"

# フィルタ付き検索
curl "http://localhost:8000/api/v1/search?country=US&gics_sector=40"

# トランスクリプト取得
curl "http://localhost:8000/api/v1/transcripts/15453689"
```

### MCP Server

```bash
uv run transcript-mcp
```

**MCP Tools:**

| Tool | 説明 |
|------|------|
| `search` | キーワード検索 + フィルタ |
| `get_event_transcript` | イベントID指定でトランスクリプト取得 |
| `get_company_transcript_list` | 企業のイベント一覧取得 |

**Claude Desktop 設定例:**

```json
{
  "mcpServers": {
    "transcript": {
      "command": "uv",
      "args": ["run", "transcript-mcp"],
      "cwd": "/path/to/transcript-agent"
    }
  }
}
```
