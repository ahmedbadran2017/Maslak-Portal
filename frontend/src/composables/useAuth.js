import { ref, computed } from "vue";
import { createResource } from "frappe-ui";
import { getCsrfToken, parseServerMessage } from "@/utils/helpers";

const user = ref(null);
const client = ref(null);
const isAdmin = ref(false);
const isAccountManager = ref(false);
const isClient = ref(false);
const isLoading = ref(true);
const isInitialized = ref(false);
const fullName = ref("");

const isLoggedIn = computed(() => user.value && user.value !== "Guest");
const isGuest = computed(() => !isLoggedIn.value);
const isInternal = computed(() => isAdmin.value || isAccountManager.value);

const userResource = createResource({
  url: "frappe.auth.get_logged_user",
  cache: "current_user",
});

const sessionResource = createResource({
  url: "maslak_portal.api.auth.get_session_info",
  cache: "maslak_session_info",
});

async function init() {
  if (isInitialized.value) return;
  isLoading.value = true;
  try {
    await userResource.fetch();
    user.value = userResource.data;

    if (isLoggedIn.value) {
      try {
        await sessionResource.fetch();
        const data = sessionResource.data;
        client.value = data?.client || null;
        isAdmin.value = data?.is_admin || false;
        isAccountManager.value = data?.is_account_manager || false;
        isClient.value = data?.is_client || false;
        fullName.value = data?.full_name || "";
      } catch (e) {
        client.value = null;
        isAdmin.value = false;
        isAccountManager.value = false;
        isClient.value = false;
      }
    }
  } catch (e) {
    user.value = null;
    client.value = null;
    isAdmin.value = false;
  } finally {
    isLoading.value = false;
    isInitialized.value = true;
  }
}

async function login(email, password) {
  const response = await fetch("/api/method/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Frappe-CSRF-Token": getCsrfToken(),
    },
    body: JSON.stringify({ usr: email, pwd: password }),
  });

  if (!response.ok) {
    const data = await response.json();
    throw new Error(data.message || data.exc_type || "Login failed");
  }

  isInitialized.value = false;
  await init();
  return { success: true };
}

async function logout() {
  try {
    await fetch("/api/method/logout", {
      method: "POST",
      headers: { "X-Frappe-CSRF-Token": getCsrfToken() },
    });
  } catch (e) {
    // Network error — still clear local state
  }
  user.value = null;
  client.value = null;
  isAdmin.value = false;
  isAccountManager.value = false;
  isClient.value = false;
  isInitialized.value = false;
}

export function useAuth() {
  return {
    user,
    client,
    fullName,
    isAdmin,
    isAccountManager,
    isClient,
    isInternal,
    isLoggedIn,
    isGuest,
    isLoading,
    init,
    login,
    logout,
    refreshSession: async () => {
      await sessionResource.fetch();
      const data = sessionResource.data;
      client.value = data?.client || null;
      isAdmin.value = data?.is_admin || false;
      isAccountManager.value = data?.is_account_manager || false;
      isClient.value = data?.is_client || false;
      fullName.value = data?.full_name || "";
    },
  };
}
