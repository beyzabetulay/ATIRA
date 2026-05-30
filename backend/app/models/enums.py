import enum


class ThreatSource(str, enum.Enum):
    NVD = "nvd"
    NHTSA = "nhtsa"
    GITHUB_GHSA = "github_ghsa"
    EXPLOITDB = "exploitdb"
    CISA_KEV = "cisa_kev"


class AssetCategory(str, enum.Enum):
    ECU = "ECU"
    TCU = "TCU"
    IVI = "IVI"
    ADAS = "ADAS"
    V2X = "V2X"
    IVN = "IVN"
    OBD = "OBD"
    OTA = "OTA"
    CLOUD = "CLOUD"
    KEY = "KEY"


class SafetyRelevance(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ConnectionType(str, enum.Enum):
    CAN_BUS = "can_bus"
    CAN_FD = "can_fd"
    AUTOMOTIVE_ETHERNET = "automotive_ethernet"
    LIN = "lin"
    FLEXRAY = "flexray"
    WIRELESS_BT = "wireless_bt"
    WIRELESS_WIFI = "wireless_wifi"
    WIRELESS_CELLULAR = "wireless_cellular"
    WIRELESS_V2X = "wireless_v2x"
    PHYSICAL_USB = "physical_usb"
    PHYSICAL_OBD = "physical_obd"
    PHYSICAL_DEBUG = "physical_debug"


class MappingMethod(str, enum.Enum):
    CPE_MATCH = "cpe_match"
    KEYWORD = "keyword"
    MANUAL = "manual"


class ExploitMaturity(str, enum.Enum):
    NONE = "none"
    POC = "poc"
    FUNCTIONAL = "functional"
    WEAPONIZED = "weaponized"


class AutomotiveAttackVector(str, enum.Enum):
    NETWORK_REMOTE = "network_remote"
    VEHICLE_ADJACENT = "vehicle_adjacent"
    LOCAL_WIRED = "local_wired"
    PHYSICAL = "physical"


class Annex5Category(str, enum.Enum):
    BACKEND_SERVERS = "backend_servers"
    COMMUNICATION_CHANNELS = "communication_channels"
    UPDATE_PROCEDURES = "update_procedures"
    HUMAN_ACTIONS = "human_actions"
    EXTERNAL_CONNECTIVITY = "external_connectivity"
    DATA_CODE = "data_code"
    VEHICLE_VULNERABILITIES = "vehicle_vulnerabilities"


class MitigationStatus(str, enum.Enum):
    NOT_ASSESSED = "not_assessed"
    IDENTIFIED = "identified"
    IN_PROGRESS = "in_progress"
    MITIGATED = "mitigated"
    ACCEPTED = "accepted"


class CollectionStatus(str, enum.Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class UserRole(str, enum.Enum):
    ANALYST = "analyst"
    MANAGER = "manager"
    ADMIN = "admin"
