import { Bell } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

export function HeaderAlerts() {
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  return (
    <div
      className="notification-menu"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setNotificationsOpen(false);
      }}
      onKeyDown={(event) => {
        if (event.key === "Escape") setNotificationsOpen(false);
      }}
    >
      <button
        type="button"
        className="topbar-icon"
        aria-label="Notifications"
        aria-expanded={notificationsOpen}
        onClick={() => setNotificationsOpen(!notificationsOpen)}
      >
        <Bell size={21} />
      </button>
      {notificationsOpen && (
        <section className="notification-popover" aria-label="Notifications">
          <h2>Notifications</h2>
          <Bell size={28} />
          <b>Notifications are not connected</b>
          <p>Recent work item activity is available on your dashboard.</p>
          <Link to="/dashboard" onClick={() => setNotificationsOpen(false)}>
            View activity →
          </Link>
        </section>
      )}
    </div>
  );
}
