import os
from abc import ABC, abstractmethod
from dotenv import load_dotenv
from dataclasses import dataclass

load_dotenv()

@dataclass
class StrategyConfig():
    take_profit_pct: float
    stop_loss_pct: float
    max_hold_days: int
    max_position_size: int
    monthly_pool: int

    def __post_init__(self) -> None:
        if self.take_profit_pct <= 0 or self.take_profit_pct >= 1:
            raise ValueError("take_profit_pct must be between 0 and 1")
        if self.stop_loss_pct <= 0 or self.stop_loss_pct >= 1:
            raise ValueError("stop_loss_pct must be between 0 and 1")
        if self.max_hold_days < 1:
            raise ValueError("max_hold_days must be at least 1")
        if self.max_position_size < 1:
            raise ValueError("max_position_size must be positive")
        if self.monthly_pool < self.max_position_size:
            raise ValueError("monthly_pool must be >= max_position_size")

class ConfigurationError(Exception):
    def __init__(self, config_name: str, message: str) -> None:
        super().__init__(f"[{config_name}]: {message}")


class BrokerConfig(ABC):
    @abstractmethod
    def validate(self) -> None:
        pass


class InterfaceConfig(ABC):
    @abstractmethod
    def validate(self) -> None:
        pass


class AlpacaConfig(BrokerConfig):
    CONFIG_NAME = "ALPACA"

    def __init__(self) -> None:
        self.api_key = os.getenv("ALPACA_API_KEY")
        self.secret_key = os.getenv("ALPACA_SECRET_KEY")
        self.base_url = os.getenv("ALPACA_BASE_URL")
        self.validate()

    def validate(self) -> None:
        if self.api_key is None:
            raise ConfigurationError(self.CONFIG_NAME, "Missing API Key")
        if self.secret_key is None:
            raise ConfigurationError(self.CONFIG_NAME, "Missing Secret Key")
        if self.base_url is None:
            raise ConfigurationError(self.CONFIG_NAME, "Missing Base URL")

class TelegramBotConfig(InterfaceConfig):
    CONFIG_NAME = "TELEGRAM"

    def __init__(self) -> None:
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.validate()

    def validate(self) -> None:
        if self.bot_token is None:
            raise ConfigurationError(self.CONFIG_NAME, "Missing Bot Token")
        if self.chat_id is None:
            raise ConfigurationError(self.CONFIG_NAME, "Missing Chat ID")


class AppConfig:
    def __init__(
        self,
        broker: BrokerConfig,
        interface: InterfaceConfig,
        strategy: StrategyConfig
    ) -> None:
        self.broker = broker
        self.interface = interface
        self.strategy = strategy

def get_config() -> AppConfig:
    return AppConfig(
        broker=AlpacaConfig(),
        interface=TelegramBotConfig(),
        strategy=StrategyConfig(
            take_profit_pct=float(os.getenv("TAKE_PROFIT_PCT", "0.15")),
            stop_loss_pct=float(os.getenv("STOP_LOSS_PCT", "0.05")),
            max_hold_days=int(os.getenv("MAX_HOLD_DAYS", "30")),
            max_position_size=int(os.getenv("MAX_POSITION_SIZE", "75")),
            monthly_pool=int(os.getenv("MONTHLY_POOL", "300")),
        ),
    )
