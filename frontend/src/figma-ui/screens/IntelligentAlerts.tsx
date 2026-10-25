import { AlertTriangle, Info, AlertCircle, Filter } from "lucide-react";
import { useState } from "react";

const alerts = [
  {
    id: 1,
    type: "critical",
    title: "Flood Risk - Immediate Action Required",
    description:
      "Heavy rainfall predicted in next 48 hours. Water level in Field A exceeds safe threshold. Activate emergency drainage immediately.",
    timestamp: "2 hours ago",
    location: "Field A, Zone 1",
    source: "AI Prediction + Weather API",
  },
  {
    id: 2,
    type: "critical",
    title: "Pest Activity Detected",
    description:
      "IoT sensors detected unusual movement patterns consistent with rice weevil activity in Field E. Immediate inspection recommended.",
    timestamp: "3 hours ago",
    location: "Field E, Zone 3",
    source: "IoT Sensors",
  },
  {
    id: 3,
    type: "warning",
    title: "High Soil Humidity Alert",
    description:
      "Soil humidity exceeded 70% threshold in multiple zones. Risk of root rot. Reduce irrigation and improve drainage.",
    timestamp: "5 hours ago",
    location: "Fields A, B, C",
    source: "Soil Moisture Sensors",
  },
  {
    id: 4,
    type: "warning",
    title: "Extreme Temperature Warning",
    description:
      "Temperature expected to reach 35°C tomorrow. Apply mulch and increase irrigation to prevent heat stress.",
    timestamp: "8 hours ago",
    location: "All Fields",
    source: "Weather Forecast API",
  },
  {
    id: 5,
    type: "info",
    title: "Optimal Harvest Window Approaching",
    description:
      "Field D will reach optimal maturity in 10-12 days. Schedule harvesting equipment and labor accordingly.",
    timestamp: "1 day ago",
    location: "Field D",
    source: "AI Growth Model",
  },
  {
    id: 6,
    type: "info",
    title: "Fertilization Schedule Reminder",
    description:
      "Next fertilization cycle due in 3 days for Fields B and C. Prepare nitrogen-rich fertilizer application.",
    timestamp: "1 day ago",
    location: "Fields B, C",
    source: "Crop Management System",
  },
  {
    id: 7,
    type: "warning",
    title: "Wind Speed Alert",
    description:
      "Wind speeds expected to reach 45 km/h this evening. Secure loose equipment and check irrigation systems.",
    timestamp: "2 days ago",
    location: "All Fields",
    source: "Weather Station",
  },
  {
    id: 8,
    type: "info",
    title: "Sensor Battery Low",
    description:
      "Temperature sensor #12 battery level at 15%. Schedule maintenance visit to replace battery.",
    timestamp: "2 days ago",
    location: "Field C, Sensor #12",
    source: "System Monitoring",
  },
];

const getAlertIcon = (type: string) => {
  switch (type) {
    case "critical":
      return <AlertTriangle className="w-5 h-5" />;
    case "warning":
      return <AlertCircle className="w-5 h-5" />;
    case "info":
      return <Info className="w-5 h-5" />;
    default:
      return <Info className="w-5 h-5" />;
  }
};

const getAlertStyle = (type: string) => {
  switch (type) {
    case "critical":
      return "bg-red-50 border-red-500 text-red-700";
    case "warning":
      return "bg-yellow-50 border-yellow-500 text-yellow-700";
    case "info":
      return "bg-blue-50 border-blue-500 text-blue-700";
    default:
      return "bg-gray-50 border-gray-500 text-gray-700";
  }
};

export default function IntelligentAlerts() {
  const [filter, setFilter] = useState<"all" | "critical" | "warning" | "info">("all");

  const filteredAlerts = filter === "all" ? alerts : alerts.filter((a) => a.type === filter);

  const criticalCount = alerts.filter((a) => a.type === "critical").length;
  const warningCount = alerts.filter((a) => a.type === "warning").length;
  const infoCount = alerts.filter((a) => a.type === "info").length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">Intelligent Alerts</h1>
          <p className="text-gray-600 mt-1">Real-time notifications and recommendations</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
          <Filter className="w-5 h-5" />
          Filter
        </button>
      </div>

      {/* Alert Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div
          onClick={() => setFilter("all")}
          className={`bg-white rounded-xl p-6 border-2 cursor-pointer transition-all ${
            filter === "all" ? "border-[#2E7D32] shadow-md" : "border-gray-200"
          }`}
        >
          <p className="text-sm text-gray-600 mb-1">Total Alerts</p>
          <p className="text-3xl font-bold text-gray-800">{alerts.length}</p>
        </div>
        <div
          onClick={() => setFilter("critical")}
          className={`bg-red-50 rounded-xl p-6 border-2 cursor-pointer transition-all ${
            filter === "critical" ? "border-red-500 shadow-md" : "border-red-200"
          }`}
        >
          <p className="text-sm text-gray-600 mb-1">Critical</p>
          <p className="text-3xl font-bold text-red-600">{criticalCount}</p>
        </div>
        <div
          onClick={() => setFilter("warning")}
          className={`bg-yellow-50 rounded-xl p-6 border-2 cursor-pointer transition-all ${
            filter === "warning" ? "border-yellow-500 shadow-md" : "border-yellow-200"
          }`}
        >
          <p className="text-sm text-gray-600 mb-1">Warning</p>
          <p className="text-3xl font-bold text-yellow-600">{warningCount}</p>
        </div>
        <div
          onClick={() => setFilter("info")}
          className={`bg-blue-50 rounded-xl p-6 border-2 cursor-pointer transition-all ${
            filter === "info" ? "border-blue-500 shadow-md" : "border-blue-200"
          }`}
        >
          <p className="text-sm text-gray-600 mb-1">Informational</p>
          <p className="text-3xl font-bold text-blue-600">{infoCount}</p>
        </div>
      </div>

      {/* Alert List */}
      <div className="space-y-4">
        {filteredAlerts.map((alert) => (
          <div
            key={alert.id}
            className={`p-6 rounded-xl border-l-4 ${getAlertStyle(alert.type)}`}
          >
            <div className="flex items-start gap-4">
              <div className={`mt-1 ${alert.type === "critical" ? "text-red-600" : alert.type === "warning" ? "text-yellow-600" : "text-blue-600"}`}>
                {getAlertIcon(alert.type)}
              </div>
              <div className="flex-1">
                <div className="flex items-start justify-between mb-2">
                  <h3 className="text-lg font-semibold text-gray-800">{alert.title}</h3>
                  <span className="text-sm text-gray-500 whitespace-nowrap ml-4">
                    {alert.timestamp}
                  </span>
                </div>
                <p className="text-gray-700 mb-3">{alert.description}</p>
                <div className="flex items-center gap-6 text-sm">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-600">Location:</span>
                    <span className="text-gray-700">{alert.location}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-600">Source:</span>
                    <span className="text-gray-700">{alert.source}</span>
                  </div>
                </div>
                <div className="mt-4 flex gap-3">
                  <button className="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 text-sm font-medium">
                    View Details
                  </button>
                  <button className="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 text-sm font-medium">
                    Mark as Read
                  </button>
                  {alert.type === "critical" && (
                    <button className="px-4 py-2 bg-[#2E7D32] text-white rounded-lg hover:bg-[#1B5E20] text-sm font-medium">
                      Take Action
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
