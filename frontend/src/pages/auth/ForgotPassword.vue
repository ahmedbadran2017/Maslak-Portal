<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100 p-4">
    <div class="w-full max-w-md">
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-brand-600 rounded-2xl mb-4">
          <span class="text-white font-bold text-2xl">M</span>
        </div>
        <h1 class="text-2xl font-bold text-gray-900">{{ t('auth.forgot_password') }}</h1>
        <p class="text-gray-500 mt-1">Enter your email to reset your password</p>
      </div>
      <div class="card">
        <form @submit.prevent="handleReset" class="space-y-5">
          <div>
            <label class="label">{{ t('auth.email') }}</label>
            <input v-model="email" type="email" required class="input-field" />
          </div>
          <button type="submit" class="btn-primary w-full">Send Reset Link</button>
        </form>
        <router-link to="/maslak/login" class="block text-center text-sm text-brand-600 mt-4 hover:underline">
          {{ t('common.back') }} to login
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";
const { t } = useI18n();
const email = ref("");
function handleReset() {
  // TODO: implement password reset
}
</script>
