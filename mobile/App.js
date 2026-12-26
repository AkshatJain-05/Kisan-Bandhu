import React, { useEffect, useState, useRef } from "react";
import {
  View,
  Text,
  Pressable,
  TextInput,
  Image,
  ScrollView,
  Alert,
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  StatusBar,
} from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import Constants from "expo-constants";
import * as Store from "expo-secure-store";
import { client } from "./api.mjs";

const host = Constants.expoConfig?.hostUri?.split(":")[0] || "10.0.2.2";
const base = (
  process.env.EXPO_PUBLIC_API_URL || "http://" + host + ":8000"
).replace(/\/$/, "");
const api = client(base),
  key = "kb.session";
const green = "#075440",
  mint = "#e1f1e7",
  ink = "#163e34",
  gold = "#ffda80",
  white = "#fff";
const row = { flexDirection: "row", alignItems: "center", gap: 9 },
  card = { padding: 19, gap: 12, backgroundColor: white, borderRadius: 22 };
const ist = () => new Date(Date.now() + 19800000).toISOString();
const future = (s) => s.slot_date + "T" + s.start_time > ist().slice(0, 19);
const date = (d) => d.split("-").reverse().join("/");
const when = (s) =>
  date(s.slot_date) +
  "   •   " +
  s.start_time.slice(0, 5) +
  " – " +
  s.end_time.slice(0, 5);
const tomorrow = () =>
  new Date(Date.now() + 106200000).toISOString().slice(0, 10);
function Copy({ children, size = 16, color = ink, bold = false }) {
  return (
    <Text
      style={{
        color,
        fontSize: size,
        fontWeight: bold ? "700" : "400",
        lineHeight: size * 1.42,
      }}
    >
      {children}
    </Text>
  );
}
export default function App() {
  return (
    <SafeAreaProvider>
      <Screen />
    </SafeAreaProvider>
  );
}
function Screen() {
  const [hi, H] = useState(false),
    [user, U] = useState(null),
    [page, P] = useState("find"),
    [busy, B] = useState(true),
    [error, E] = useState("");
  const [form, F] = useState({
    phone: "",
    name: "",
    otp: "",
    district: "Rajgarh",
    crop: "WHEAT",
    search: "",
    slot_date: tomorrow(),
    start_time: "10:00",
    end_time: "11:00",
    capacity: "12",
  });
  const [mode, M] = useState("login"),
    [sent, S] = useState(false),
    [centers, C] = useState(null),
    [center, D] = useState(null),
    [slots, L] = useState([]),
    [visits, V] = useState([]);
  const scroll = useRef(),
    lock = useRef(false);
  const t = (a, b) => (hi ? b : a),
    officer = user?.role === "OFFICER",
    phone = "+91" + form.phone;
  function go(p) {
    P(p);
    E("");
    scroll.current?.scrollTo({ y: 0, animated: false });
  }
  async function logout() {
    api.authorize("");
    U(null);
    S(false);
    M("login");
    C(null);
    D(null);
    L([]);
    V([]);
    F((f) => ({ ...f, name: "", phone: "", otp: "", search: "" }));
    go("find");
    await Store.deleteItemAsync(key);
  }
  async function run(action) {
    if (lock.current) return;
    lock.current = true;
    B(true);
    E("");
    try {
      await action();
    } catch (e) {
      if (e.status === 401) await logout();
      E(
        e.status === 401
          ? t("Sign in again", "दोबारा लॉग इन करें")
          : e.name === "AbortError" || e instanceof TypeError
            ? t("Check the server and Wi-Fi. ", "सर्वर और वाई-फाई जाँचें। ") + base
            : e.message,
      );
      scroll.current?.scrollTo({ y: 0 });
    } finally {
      lock.current = false;
      B(false);
    }
  }
  async function restore() {
    const session = JSON.parse((await Store.getItemAsync(key)) || "null");
    if (session?.base === base) {
      api.authorize(session.token);
      U(await api.me());
    }
  }
  useEffect(() => {
    run(restore);
  }, []);
  async function send() {
    if (
      !/^\d{10}$/.test(form.phone) ||
      (mode === "register" && !form.name.trim())
    )
      throw Error(
        t("Check your name and 10-digit number.", "नाम और 10 अंक का नंबर जाँचें।"),
      );
    await api.otp(mode, phone, form.name.trim());
    F({ ...form, otp: "" });
    S(true);
  }
  async function verify() {
    if (!/^\d{6}$/.test(form.otp))
      throw Error(t("Enter six digits", "छह अंक डालें"));
    const { access_token: token } = await api.verify(mode, phone, form.otp);
    api.authorize(token);
    await Store.setItemAsync(key, JSON.stringify({ base, token }));
    S(false);
    await restore();
  }
  async function find() {
    C(null);
    F({ ...form, search: "" });
    if (!form.district.trim() || !form.crop.trim())
      throw Error(t("Enter district and crop", "जिला और फसल भरें"));
    C(await api.centers(form.district.trim(), form.crop.trim()));
  }
  async function open(c) {
    const items = await api.slots(c.id);
    D(c);
    L(items.filter(future));
    go("slots");
  }
  async function history() {
    V(await api.visits());
    go("visits");
  }
  async function publish() {
    const { slot_date, start_time, end_time, capacity } = form;
    if (
      !/^\d{4}-\d\d-\d\d$/.test(slot_date) ||
      ![start_time, end_time].every((x) =>
        /^([01]\d|2[0-3]):[0-5]\d$/.test(x),
      ) ||
      !/^\d+$/.test(capacity)
    )
      throw Error(
        t("Check date, time and capacity", "दिनांक, समय और क्षमता जाँचें"),
      );
    await api.publish({
      center_id: center.id,
      slot_date,
      start_time,
      end_time,
      capacity: Number(capacity),
    });
    go("slots");
    await open(center);
  }
  function confirm(label, detail, action) {
    Alert.alert(label, detail, [
      { text: t("Go back", "वापस"), style: "cancel" },
      { text: label, onPress: () => run(action) },
    ]);
  }
  function button(label, action, kind = "green", flex = false) {
    return (
      <Pressable
        accessibilityRole="button"
        disabled={busy}
        onPress={() => run(action)}
        style={({ pressed }) => ({
          backgroundColor:
            kind === "green"
              ? green
              : kind === "gold"
                ? gold
                : kind === "red"
                  ? "#ffe9de"
                  : mint,
          borderRadius: 15,
          minHeight: 48,
          padding: 11,
          alignItems: "center",
          justifyContent: "center",
          opacity: pressed ? 0.65 : 1,
          ...(flex ? { flex: 1 } : {}),
        })}
      >
        <Copy
          bold
          color={kind === "green" ? white : kind === "red" ? "#983620" : green}
        >
          {label}
        </Copy>
      </Pressable>
    );
  }
  function input(id, label, num = false, max = 100) {
    return (
      <View style={{ gap: 6 }}>
        <Copy size={14} bold>
          {label}
        </Copy>
        <TextInput
          accessibilityLabel={label}
          editable={!busy}
          keyboardType={num ? "number-pad" : "default"}
          maxLength={max}
          value={form[id]}
          onChangeText={(x) => {
            F({ ...form, [id]: num ? x.replace(/\D/g, "") : x });
            if (["district", "crop"].includes(id)) C(null);
          }}
          style={{
            fontSize: 18,
            color: ink,
            borderWidth: 1,
            borderColor: "#c9dace",
            backgroundColor: "#f9fbf7",
            borderRadius: 13,
            padding: 13,
          }}
        />
      </View>
    );
  }
  const filtered = centers?.filter((c) =>
    [c.tehsil, c.society_name, c.center_location, c.center_number]
      .join(" ")
      .toLowerCase()
      .includes(form.search.trim().toLowerCase()),
  );
  const title = (x) => (
    <Copy size={23} bold>
      {x}
    </Copy>
  );
  const findLabel = t("Centres", "केंद्र"),
    visitLabel = t("My bookings", "मेरी बुकिंग");
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: "#f2f6ee" }}>
      <StatusBar barStyle="dark-content" />
      <View
        style={{
          ...row,
          paddingHorizontal: 18,
          paddingVertical: 10,
          backgroundColor: white,
        }}
      >
        <Image
          source={require("./logo.jpg")}
          resizeMode="contain"
          style={{ width: 52, height: 45 }}
        />
        <View style={{ flex: 1 }}>
          <Copy size={19} bold>
            Kisan Bandhu
          </Copy>
        </View>
        {button(hi ? "English" : "हिन्दी", () => H(!hi), "light")}
      </View>
      <KeyboardAvoidingView
        behavior={Platform.OS === "ios" ? "padding" : undefined}
        style={{ flex: 1 }}
      >
        <ScrollView
          ref={scroll}
          keyboardShouldPersistTaps="handled"
          contentContainerStyle={{ padding: 17, gap: 14, paddingBottom: 44 }}
        >
          {busy && <ActivityIndicator color={green} />}
          {!!error && (
            <View
              accessibilityRole="alert"
              style={{ ...card, backgroundColor: "#ffebdf" }}
            >
              <Copy color="#932d12">{error}</Copy>
            </View>
          )}
          {!user ? (
            <>
              <View
                style={{ ...card, backgroundColor: green, paddingVertical: 29 }}
              >
                <Copy size={13} bold color={gold}>
                  {t(
                    "MADHYA PRADESH   /   PROCUREMENT",
                    "मध्य प्रदेश   /   उपार्जन",
                  )}
                </Copy>
                <Copy size={29} color={white} bold>
                  {t("Plan your visit to the mandi", "मंडी जाने का समय चुनें")}
                </Copy>
                <Copy color="#d4efde">
                  {t(
                    "Find a centre, check available times and reserve your slot.",
                    "केंद्र खोजें, उपलब्ध समय देखें और स्लॉट बुक करें।",
                  )}
                </Copy>
              </View>
              <View style={card}>
                {sent ? (
                  <>
                    {title(t("Verify your number", "नंबर सत्यापित करें"))}
                    <Copy>{phone}</Copy>
                    {input("otp", t("6-digit OTP", "6 अंक का OTP"), true, 6)}
                    <Copy size={14}>
                      {t(
                        "Development mode • Check the backend terminal for the code.",
                        "टेस्ट मोड • कोड बैकएंड टर्मिनल में देखें।",
                      )}
                    </Copy>
                    {button(t("Verify & continue", "आगे बढ़ें"), verify)}
                    {button(
                      t("Resend after 60s", "60 सेकंड बाद दोबारा भेजें"),
                      send,
                      "light",
                    )}
                    {button(
                      t("Change number", "नंबर बदलें"),
                      () => S(false),
                      "light",
                    )}
                  </>
                ) : (
                  <>
                    <View style={row}>
                      {["login", "register"].map((v, i) => (
                        <View key={v} style={{ flex: 1 }}>
                          {button(
                            i
                              ? t("Register", "पंजीकरण")
                              : t("Sign in", "लॉग इन"),
                            () => M(v),
                            mode === v ? "green" : "light",
                          )}
                        </View>
                      ))}
                    </View>
                    {mode === "register" &&
                      input("name", t("Full name", "पूरा नाम"))}
                    {input(
                      "phone",
                      t("Mobile number  (+91)", "मोबाइल नंबर  (+91)"),
                      true,
                      10,
                    )}
                    {button(t("Get OTP  →", "OTP प्राप्त करें  →"), send, "gold")}
                  </>
                )}
              </View>
            </>
          ) : (
            <>
              {page === "find" && (
                <>
                  <View style={{ ...card, backgroundColor: green }}>
                    <Copy color={gold} bold size={13}>
                      {officer ? t("OFFICER", "अधिकारी") : t("FARMER", "किसान")}
                    </Copy>
                    <Copy color={white} size={24} bold>
                      {t("Namaste, ", "नमस्ते, ")}
                      {user.name}
                    </Copy>
                  </View>
                  <View style={card}>
                    {title(t("Find a centre", "खरीद केंद्र खोजें"))}
                    {input("district", t("District", "जिला (अंग्रेज़ी में)"))}
                    {input("crop", t("Crop", "फसल (अंग्रेज़ी में)"))}
                    {button(t("Search centres", "केंद्र खोजें"), find)}
                  </View>
                  {centers && (
                    <>
                      {input(
                        "search",
                        t(
                          "Filter by village, society or number",
                          "गाँव, समिति या क्रमांक से खोजें",
                        ),
                      )}
                      <Copy bold>
                        {filtered.length} {findLabel}
                      </Copy>
                      {filtered.map((c) => (
                        <View key={c.id} style={card}>
                          <Copy color={green} size={14} bold>
                            {c.tehsil} • {c.crop}{" "}
                            {c.center_number != null
                              ? "#" + c.center_number
                              : ""}
                          </Copy>
                          <Copy size={18} bold>
                            {c.society_name}
                          </Copy>
                          <Copy>{c.center_location}</Copy>
                          {button(
                            t("View slots  →", "स्लॉट देखें  →"),
                            () => open(c),
                            "light",
                          )}
                        </View>
                      ))}
                    </>
                  )}
                </>
              )}
              {page === "slots" && (
                <>
                  {button(
                    t("← All centres", "← सभी केंद्र"),
                    () => go("find"),
                    "light",
                  )}
                  {title(center.society_name)}
                  <Copy>
                    {center.center_location} • {center.crop}
                  </Copy>
                  {officer &&
                    button(
                      t("+ Create slot", "+ स्लॉट बनाएँ"),
                      () => go("new"),
                      "gold",
                    )}
                  <View style={row}>
                    <View style={{ flex: 1 }}>
                      <Copy bold>
                        {t("Upcoming slots · IST", "आगामी स्लॉट · IST")}
                      </Copy>
                    </View>
                    {button(t("Refresh", "रीफ्रेश"), () => open(center), "light")}
                  </View>
                  {!slots.length && (
                    <Copy>
                      {t(
                        "No upcoming slots here. Try another centre.",
                        "कोई आगामी स्लॉट नहीं है। दूसरा केंद्र चुनें।",
                      )}
                    </Copy>
                  )}
                  {slots.map((s) => (
                    <View style={card} key={s.id}>
                      <Copy bold size={18}>
                        {when(s)}
                      </Copy>
                      <Copy>
                        {s.capacity - s.booked_count} / {s.capacity}{" "}
                        {t("places left", "स्थान खाली")}
                      </Copy>
                      <View
                        style={{
                          backgroundColor: mint,
                          borderRadius: 4,
                          height: 7,
                        }}
                      >
                        <View
                          style={{
                            height: 7,
                            borderRadius: 4,
                            backgroundColor: green,
                            width: (100 * s.booked_count) / s.capacity + "%",
                          }}
                        />
                      </View>
                      {s.status === "AVAILABLE" &&
                      s.booked_count < s.capacity ? (
                        !officer &&
                        button(t("Book slot", "स्लॉट बुक करें"), () =>
                          confirm(
                            t("Confirm booking", "बुकिंग पक्की करें"),
                            center.society_name + "\n" + when(s),
                            async () => {
                              await api.book(s.id);
                              go("visits");
                              V([]);
                              await history();
                            },
                          ),
                        )
                      ) : (
                        <Copy>{t("Unavailable", "उपलब्ध नहीं")}</Copy>
                      )}
                    </View>
                  ))}
                </>
              )}
              {page === "new" && officer && (
                <View style={card}>
                  {title(center.society_name)}
                  {input(
                    "slot_date",
                    t("Date • YYYY-MM-DD", "दिनांक • YYYY-MM-DD"),
                  )}
                  {input(
                    "start_time",
                    t("Start • HH:MM IST", "आरंभ • HH:MM IST"),
                  )}
                  {input(
                    "end_time",
                    t("End • HH:MM IST", "समाप्ति • HH:MM IST"),
                  )}
                  {input("capacity", t("Capacity", "क्षमता"), true, 6)}
                  {button(t("Publish slot", "स्लॉट प्रकाशित करें"), publish)}
                  {button(t("Back", "वापस"), () => go("slots"), "light")}
                </View>
              )}
              {page === "visits" && (
                <>
                  {title(visitLabel)}
                  {button(
                    t("Refresh bookings", "बुकिंग रीफ्रेश करें"),
                    history,
                    "light",
                  )}
                  {!visits.length && !busy && !error && (
                    <Copy>
                      {t(
                        "No bookings yet. Choose a centre to begin.",
                        "अभी कोई बुकिंग नहीं। केंद्र चुनें।",
                      )}
                    </Copy>
                  )}
                  {visits.map((v) => (
                    <View key={v.id} style={card}>
                      <Copy bold color={green}>
                        #{v.id} •{" "}
                        {v.status === "CANCELLED"
                          ? t("Cancelled", "रद्द")
                          : future(v.slot)
                            ? t("Confirmed", "पुष्टि हुई")
                            : t("Past start time", "समय बीत गया")}
                      </Copy>
                      <Copy bold size={18}>
                        {when(v.slot)}
                      </Copy>
                      <Copy>
                        {v.center.society_name} • {v.center.crop}
                      </Copy>
                      <Copy>{v.center.center_location}</Copy>
                      {v.status === "CONFIRMED" &&
                        future(v.slot) &&
                        button(
                          t("Cancel booking", "बुकिंग रद्द करें"),
                          () =>
                            confirm(
                              t("Cancel booking", "बुकिंग रद्द करें"),
                              when(v.slot),
                              async () => {
                                await api.cancel(v.id);
                                await history();
                              },
                            ),
                          "red",
                        )}
                    </View>
                  ))}
                </>
              )}
              {page === "me" && (
                <View style={card}>
                  {title(user.name)}
                  <Copy>{user.phone}</Copy>
                  <Copy>{user.role}</Copy>
                  <Copy size={14}>{base}</Copy>
                  {button(t("Sign out", "लॉग आउट"), logout, "red")}
                </View>
              )}
            </>
          )}
        </ScrollView>
      </KeyboardAvoidingView>
      {user && (
        <View style={{ ...row, backgroundColor: white, padding: 10 }}>
          {button(
            findLabel,
            () => go("find"),
            ["find", "slots", "new"].includes(page) ? "green" : "light",
            true,
          )}
          {!officer &&
            button(
              visitLabel,
              history,
              page === "visits" ? "green" : "light",
              true,
            )}
          {button(
            t("Profile", "प्रोफ़ाइल"),
            () => go("me"),
            page === "me" ? "green" : "light",
            true,
          )}
        </View>
      )}
    </SafeAreaView>
  );
}
