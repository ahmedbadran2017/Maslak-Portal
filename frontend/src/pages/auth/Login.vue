<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100 p-4">
    <div class="w-full max-w-md">
      <!-- Logo -->
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-brand-600 rounded-2xl mb-4">
          <span class="text-white font-bold text-2xl">M</span>
        </div>
        <h1 class="text-2xl font-bold text-gray-900">{{ t('app.name') }}</h1>
        <p class="text-gray-500 mt-1">{{ t('auth.login_subtitle') }}</p>
      </div>

      <!-- Login form -->
      <div class="card">
        <form @submit.prevent="handleLogin" class="space-y-5">
          <div v-if="error" class="bg-red-50 border border-red-200 rounded-lg p-3 text-sm text-red-700">
            {{ error }}
          </div>

          <div>
            <label class="label">{{ t('auth.email') }}</label>
            <input v-model="email" type="email" required class="input-field" :placeholder="t('auth.email')" autocomplete="email" />
          </div>

          <div>
            <label class="label">{{ t('auth.password') }}</label>
            <input v-model="password" type="password" required class="input-field" :placeholder="t('auth.password')" autocomplete="current-password" />
          </div>

          <button type="submit" :disabled="loading" class="btn-primary w-full flex items-center justify-center gap-2">
            <svg v-if="loading" class="animate-spin h-4 w-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
            {{ t('auth.sign_in') }}
          </button>
        </form>
      </div>

      <p class="text-center text-xs text-gray-400 mt-6">Powered by Maslak Group</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useI18n } from "vue-i18n";
import { useAuth } from "@/composables/useAuth";

const { t } = useI18n();
const router = useRouter();
const route = useRoute();
const { login, isInternal } = useAuth();

const email = ref("");
const password = ref("");
const loading = ref(false);
const error = ref("");

async function handleLogin() {
  loading.value = true;
  error.value = "";
  try {
    await login(email.value, password.value);
    const redirect = route.query.redirect;
    if (redirect) {
      router.push(redirect);
    } else {
      router.push(isInternal.value ? "/maslak/admin/dashboard" : "/maslak/dashboard");
    }
  } catch (e) {
    error.value = t('auth.login_error');
  } finally {
    loading.value = false;
  }
}
</script>
