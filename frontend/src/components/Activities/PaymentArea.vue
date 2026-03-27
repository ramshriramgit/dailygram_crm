<template>
  <div class="flex flex-col h-full bg-white px-3 sm:px-10 pb-5">
    <!-- Header -->
    <div class="flex items-center justify-between py-4 border-b mb-4">
      <h3 class="text-lg font-medium text-ink-gray-9">
        {{ __('Payment History') }}
        <span v-if="transactions.length" class="ml-2 text-sm font-normal text-ink-gray-5">
          ({{ transactions.length }} {{ transactions.length === 1 ? __('transaction') : __('transactions') }})
        </span>
      </h3>
      <Button
        v-if="canPay"
        variant="solid"
        :label="__('Add Payment')"
        @click="showPaymentModal = true"
      />
    </div>

    <!-- Loading state -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-ink-gray-4">
      <div class="animate-spin rounded-full h-8 w-8 border-2 border-t-blue-500 mb-4"></div>
      <p>{{ __('Loading transactions...') }}</p>
    </div>

    <!-- Transaction list -->
    <div v-else-if="transactions.length" class="space-y-3">
      <div
        v-for="(txn, i) in transactions"
        :key="txn.name"
        class="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 transition-colors"
      >
        <div class="flex items-center gap-4">
          <div class="flex items-center justify-center w-10 h-10 rounded-full bg-green-50 text-green-600 font-bold text-sm">
            {{ i + 1 }}
          </div>
          <div class="flex flex-col gap-1">
            <div class="flex items-center gap-2">
              <span class="font-bold text-lg text-ink-gray-9 font-mono">
                ₹{{ formatNumber(txn.amount) }}
              </span>
              <Badge
                :theme="getStatusTheme(txn.payment_status)"
                :label="__(txn.payment_status)"
              />
            </div>
            <div class="text-xs text-ink-gray-4 flex flex-col gap-0.5">
              <span v-if="txn.payment_date">{{ formatDateTime(txn.payment_date) }}</span>
              <span class="font-mono">{{ txn.razorpay_payment_id }}</span>
            </div>
          </div>
        </div>
        <div class="flex flex-col items-end gap-1 text-xs text-ink-gray-4">
          <a
            v-if="txn.name"
            :href="`/app/crm-razorpay-transaction/${txn.name}`"
            target="_blank"
            class="text-blue-500 hover:underline"
          >
            {{ __('View Record') }} ↗
          </a>
          <span class="font-mono text-xs">{{ txn.razorpay_order_id }}</span>
        </div>
      </div>
    </div>

    <!-- Empty state -->
    <div v-else class="flex flex-col items-center justify-center py-20 text-ink-gray-4">
      <div class="size-14 mb-4 opacity-20 text-4xl">💳</div>
      <p class="font-medium">{{ __('No payments recorded yet') }}</p>
      <p v-if="nominationFee" class="text-sm mt-1">
        {{ __('Total due: ₹{0}').replace('{0}', formatNumber(nominationFee)) }}
      </p>
    </div>

    <!-- Fee summary card -->
    <div v-if="nominationFee" class="mt-auto pt-4 border-t">
      <div class="border rounded-lg overflow-hidden">
        <div class="flex justify-between items-center px-4 py-3 bg-gray-50 border-b">
          <span class="text-sm text-ink-gray-6">{{ __('Nomination Fee') }}</span>
          <span class="font-mono font-medium text-ink-gray-9">₹{{ formatNumber(nominationFee) }}</span>
        </div>
        <div v-if="totalPaid > 0" class="flex justify-between items-center px-4 py-3 bg-gray-50 border-b">
          <span class="text-sm text-ink-gray-6">{{ __('Total Collected') }}</span>
          <span class="font-mono font-medium text-green-600">₹{{ formatNumber(totalPaid) }}</span>
        </div>
        <div class="flex justify-between items-center px-4 py-3" :class="remaining > 0 ? 'bg-orange-50' : 'bg-green-50'">
          <span class="font-medium text-sm" :class="remaining > 0 ? 'text-orange-700' : 'text-green-700'">
            {{ remaining > 0 ? __('Remaining') : __('Fully Paid ✓') }}
          </span>
          <span class="font-mono font-bold text-lg" :class="remaining > 0 ? 'text-orange-700' : 'text-green-700'">
            ₹{{ formatNumber(remaining) }}
          </span>
        </div>
      </div>
    </div>

    <!-- Part Payment Dialog -->
    <Dialog
      v-model="showPaymentModal"
      :options="{
        title: __('Record a Payment'),
        size: 'sm',
        actions: [
          {
            label: __('Open Razorpay Checkout'),
            variant: 'solid',
            onClick: initiatePayment,
            loading: loading,
          },
        ],
      }"
    >
      <template #body-content>
        <div class="p-4 space-y-4">
          <div v-if="remaining > 0" class="text-sm text-ink-gray-6 bg-gray-50 rounded p-3">
            {{ __('Remaining balance') }}: <strong class="font-mono">₹{{ formatNumber(remaining) }}</strong>
          </div>
          <FormControl
            type="number"
            :label="__('Amount to collect (INR)')"
            v-model="paymentAmount"
            :placeholder="remaining > 0 ? String(remaining) : '0'"
          />
        </div>
      </template>
    </Dialog>
  </div>
</template>

<script setup>
import { Badge, Button, Dialog, FormControl, call, toast } from 'frappe-ui'
import { ref, computed, onMounted } from 'vue'

const props = defineProps({
  doctype: { type: String, required: true },
  docname: { type: String, required: true },
  doc: { type: Object, required: true },
})

const showPaymentModal = ref(false)
const paymentAmount = ref('')
const loading = ref(false)
const isLoading = ref(false)
const transactions = ref([])

const nominationFee = computed(() => props.doc.nomination_fee || 0)
const totalPaid = computed(() => props.doc.total_paid || 0)
const remaining = computed(() => Math.max(0, nominationFee.value - totalPaid.value))
const canPay = computed(() => nominationFee.value > 0 && remaining.value > 0)

function formatNumber(n) {
  return (n || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatDateTime(dt) {
  if (!dt) return ''
  return new Date(dt).toLocaleString('en-IN', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function getStatusTheme(status) {
  const map = { Completed: 'green', Pending: 'orange', Failed: 'red', Authorized: 'blue', Refunded: 'gray' }
  return map[status] || 'gray'
}

async function loadTransactions() {
  isLoading.value = true
  try {
    transactions.value = await call('crm.api.razorpay_api.get_transactions', {
      doctype: props.doctype,
      docname: props.docname,
    })
  } catch (err) {
    toast.error(err.messages?.[0] || __('Failed to load transactions'))
  } finally {
    isLoading.value = false
  }
}

onMounted(() => loadTransactions())

async function initiatePayment() {
  const amt = parseFloat(paymentAmount.value)
  if (!amt || amt <= 0) {
    toast.error(__('Please enter a valid amount'))
    return
  }
  if (remaining.value > 0 && amt > remaining.value) {
    toast.error(__('Amount cannot exceed remaining balance of ₹{0}').replace('{0}', formatNumber(remaining.value)))
    return
  }

  loading.value = true
  try {
    const order = await call('crm.api.razorpay_api.get_razorpay_order', {
      doctype: props.doctype,
      docname: props.docname,
      amount: amt,
    })

    const options = {
      key: window.frappe?.boot?.razorpay_key,
      amount: order.amount,
      currency: order.currency,
      name: 'Dailygram.News',
      description: `${props.doc.award_event || 'Nomination Fee'} — ${props.docname}`,
      order_id: order.id,
      handler: async (response) => {
        try {
          const res = await call('crm.api.razorpay_api.verify_razorpay_payment', {
            doctype: props.doctype,
            docname: props.docname,
            razorpay_order_id: response.razorpay_order_id,
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_signature: response.razorpay_signature,
          })
          if (res.status === 'success') {
            toast.success(res.message)
            showPaymentModal.value = false
            window.location.reload()
          }
        } catch (err) {
          toast.error(err.messages?.[0] || __('Payment verification failed'))
        }
      },
      prefill: {
        name: props.doc.lead_name || props.doc.deal_title || props.doc.name,
        email: props.doc.email_id || props.doc.email,
        contact: props.doc.mobile_no,
      },
      theme: { color: '#3B82F6' },
    }

    const rzp = new window.Razorpay(options)
    rzp.open()
  } catch (err) {
    toast.error(err.messages?.[0] || __('Failed to create Razorpay order'))
  } finally {
    loading.value = false
  }
}
</script>
