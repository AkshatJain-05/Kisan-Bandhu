// Run only against an isolated demo server with its output redirected to the supplied file.
import { client } from "./api.mjs";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
async function login(phone, mode) {
  const api = client("http://127.0.0.1:8000");
  await api.otp(mode, phone, "Practice");
  const line = readFileSync(process.argv[2], "utf8")
    .split("\n")
    .filter((x) => x.includes("OTP for " + phone))
    .pop();
  const code = line.match(/\d{6}$/)[0];
  await assert.rejects(
    api.verify(mode, phone, code === "111111" ? "222222" : "111111"),
    { status: 400 },
  );
  api.authorize((await api.verify(mode, phone, code)).access_token);
  return api;
}
const a = await login("+918" + String(Date.now()).slice(-9), "register");
assert.equal((await a.me()).role, "FARMER");
const centers = await a.centers("Rajgarh", "WHEAT");
const id = centers[0].id;
const officer = await login("+919000000001", "login");
assert.equal((await officer.me()).role, "OFFICER");
const data = {
  center_id: id,
  slot_date: new Date(Date.now() + 172800000).toISOString().slice(0, 10),
  start_time: "12:00",
  end_time: "13:00",
  capacity: 1,
};
await assert.rejects(a.publish(data), { status: 403 });
const slot = await officer.publish(data);
const b = await a.book(slot.id);
assert.equal((await a.visits())[0].center.id, id);
await assert.rejects(a.book(slot.id), { status: 400 });
assert.equal((await a.cancel(b.id)).status, "CANCELLED");
assert.equal((await a.slots(id)).find((x) => x.id === slot.id).booked_count, 0);
console.log(
  "Passed OTP, roles, " +
    centers.length +
    " centres, publication, booking, history, full slot and cancellation",
);
