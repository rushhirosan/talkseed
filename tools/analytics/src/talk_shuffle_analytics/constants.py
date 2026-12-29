"""公開してよい定数。認証情報は含めない。"""

APP_NAME = "Talk Shuffle"
IOS_APP_ID = "6760679042"
ANDROID_PACKAGE = "com.talkseed.app"

EMAIL_FROM = "rushhirosan@gmail.com"
EMAIL_TO = "mose-rushhirosan@dotmail.com"
EMAIL_SUBJECT_PREFIX = "Talk Shuffle Growth"

ASC_API_BASE = "https://api.appstoreconnect.apple.com"
ASC_AUDIENCE = "appstoreconnect-v1"
GCS_API_BASE = "https://storage.googleapis.com/storage/v1"
GMAIL_SEND_URL = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL_SEND_SCOPE = "https://www.googleapis.com/auth/gmail.send"
GCS_READ_SCOPE = "https://www.googleapis.com/auth/devstorage.read_only"

# App Analytics の Date は UTC。Sales and Trends の PT とは別。
IOS_TIMEZONE = "UTC"
# Play Console のインストール統計は Pacific Time。
ANDROID_TIMEZONE = "America/Los_Angeles"

# Apple 公式の Completeness（日次レポートが確定するまでの日数）
IOS_COMPLETENESS_DAYS = {
    "discovery": 3,
    "downloads": 2,
    "sessions": 5,
    "installs": 5,
}

# Play の月次 CSV は日次キャプチャ後 3〜7 日で掲載される。
ANDROID_MAX_DELAY_DAYS = 7

PRIVACY_THRESHOLD_USERS = 5

# Apple 公式: 生成された report instance は 35 日で削除される。
IOS_INSTANCE_RETENTION_DAYS = 35
# 直近 28 日と前 28 日の比較に必要な日数。
IOS_HISTORY_DAYS_FOR_28D_COMPARE = 56

IOS_CUSTOM_CONVERSION_DEFINITION = (
    "独自指標 custom_first_time_downloads_per_impressions。"
    "First-time Download ÷ Analytics Reports の Impression。"
    "Impression は Product Page Views を含まない。"
)
IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION = (
    "Apple 公式 Conversion Rate は Total downloads and pre-orders ÷ unique device impressions。"
    "公式 Impressions は Product Page Views を含む。"
    "Analytics Reports の Unique Counts はスライス内の値で、公式転換率は再現できない。"
)
ANDROID_CONVERSION_DEFINITION = (
    "期間の Store listing acquisitions 合計 ÷ Store listing visitors 合計。"
    "日別転換率の単純平均ではない。"
)

IOS_REPORT_DISCOVERY = "App Store Discovery and Engagement Standard"
IOS_REPORT_DOWNLOADS = "App Downloads Standard"
IOS_REPORT_SESSIONS = "App Sessions Standard"
IOS_REPORT_INSTALLS = "App Store Installations and Deletions Standard"

# レポート名は API 上で揺れることがあるため、部分一致でも拾う。
IOS_REPORT_ALIASES = {
    "discovery": (
        "App Store Discovery and Engagement Standard",
        "App Store Discovery and Engagement",
    ),
    "downloads": (
        "App Downloads Standard",
        "App Store Downloads Standard",
        "App Store Downloads",
    ),
    "sessions": (
        "App Sessions Standard",
        "App Sessions",
    ),
    "installs": (
        "App Store Installations and Deletions Standard",
        "App Store Installations and Deletions",
        "App Store Installation and Deletion Standard",
    ),
}
