export function getCsrfToken() {
  return (
    window.csrf_token ||
    document.cookie.match(/csrf_token=([^;]+)/)?.[1] ||
    ""
  );
}

export function parseServerMessage(result, fallback = "An error occurred") {
  try {
    if (result?._server_messages) {
      const messages = JSON.parse(result._server_messages);
      if (messages && messages[0]) {
        const parsed = JSON.parse(messages[0]);
        return parsed.message || fallback;
      }
    }
  } catch {
    // Parsing failed
  }
  return result?.message || fallback;
}

export function formatDate(dateStr, options = {}) {
  if (!dateStr) return "";
  const date = new Date(dateStr);
  if (isNaN(date.getTime())) return dateStr;

  const now = new Date();
  const diffMs = now - date;
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  if (diffDays < 7) return `${diffDays} days ago`;

  return date.toLocaleDateString(options.locale || undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatCurrency(amount, currency = "USD") {
  if (amount == null) return "$0.00";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
  }).format(amount);
}

export function statusKey(status) {
  const normalized = (status || "unknown").toLowerCase().replace(/\s+/g, "_");
  return `statuses.${normalized}`;
}

export function statusClasses(status) {
  const map = {
    "Draft": { bg: "bg-gray-50 text-gray-700", dot: "bg-gray-400" },
    "Sourcing": { bg: "bg-blue-50 text-blue-700", dot: "bg-blue-500" },
    "Quoted": { bg: "bg-purple-50 text-purple-700", dot: "bg-purple-500" },
    "Approved": { bg: "bg-green-50 text-green-700", dot: "bg-green-500" },
    "Ordered": { bg: "bg-indigo-50 text-indigo-700", dot: "bg-indigo-500" },
    "Closed": { bg: "bg-gray-50 text-gray-600", dot: "bg-gray-400" },
    "Cancelled": { bg: "bg-red-50 text-red-700", dot: "bg-red-500" },
    "Sent": { bg: "bg-blue-50 text-blue-700", dot: "bg-blue-500" },
    "Under Review": { bg: "bg-yellow-50 text-yellow-700", dot: "bg-yellow-500" },
    "Revised": { bg: "bg-orange-50 text-orange-700", dot: "bg-orange-500" },
    "Rejected": { bg: "bg-red-50 text-red-700", dot: "bg-red-500" },
    "Partially Paid": { bg: "bg-yellow-50 text-yellow-700", dot: "bg-yellow-500" },
    "Paid": { bg: "bg-green-50 text-green-700", dot: "bg-green-500" },
    "Overdue": { bg: "bg-red-50 text-red-700", dot: "bg-red-500" },
    "Preparing": { bg: "bg-gray-50 text-gray-700", dot: "bg-gray-400" },
    "Quality Check": { bg: "bg-yellow-50 text-yellow-700", dot: "bg-yellow-500" },
    "At Warehouse": { bg: "bg-blue-50 text-blue-700", dot: "bg-blue-500" },
    "Customs Clearance": { bg: "bg-orange-50 text-orange-700", dot: "bg-orange-500" },
    "In Transit": { bg: "bg-purple-50 text-purple-700", dot: "bg-purple-500" },
    "Arrived at Port": { bg: "bg-indigo-50 text-indigo-700", dot: "bg-indigo-500" },
    "Last Mile": { bg: "bg-cyan-50 text-cyan-700", dot: "bg-cyan-500" },
    "Delivered": { bg: "bg-green-50 text-green-700", dot: "bg-green-500" },
    "Normal": { bg: "bg-gray-50 text-gray-700", dot: "bg-gray-400" },
    "Urgent": { bg: "bg-orange-50 text-orange-700", dot: "bg-orange-500" },
    "Critical": { bg: "bg-red-50 text-red-700", dot: "bg-red-500" },
  };
  return map[status] || { bg: "bg-gray-100 text-gray-600", dot: "bg-gray-400" };
}
