export function client(base) {
  let token = "";
  async function request(path, body, method = body ? "POST" : "GET") {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 15000);
    try {
      const res = await fetch(base + path, {
        method,
        signal: controller.signal,
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: "Bearer " + token } : {}),
        },
        body: body ? JSON.stringify(body) : undefined,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok || data === null) {
        const detail = data?.detail;
        const message = Array.isArray(detail)
          ? detail.map((x) => x.msg).join(", ")
          : detail;
        throw Object.assign(
          new Error(message || "Server error " + res.status),
          { status: res.status },
        );
      }
      return data;
    } finally {
      clearTimeout(timer);
    }
  }
  return {
    authorize(value) {
      token = value;
    },
    otp: (mode, phone, name) =>
      request(
        "/auth/" + mode,
        mode === "register" ? { phone, name } : { phone },
      ),
    verify: (mode, phone, otp) =>
      request("/auth/" + mode + "/verify", { phone, otp }),
    me: () => request("/auth/me"),
    centers: (d, c) =>
      request(
        "/centers/?district=" +
          encodeURIComponent(d) +
          "&crop=" +
          encodeURIComponent(c),
      ),
    slots: (id) => request("/slots/?center_id=" + id),
    publish: (data) => request("/slots/", data),
    book: (id) => request("/bookings/", { slot_id: id }),
    visits: () => request("/bookings/visits"),
    cancel: (id) => request("/bookings/" + id, undefined, "DELETE"),
  };
}
