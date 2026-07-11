<template>
  <div class="max-w-5xl mx-auto space-y-4 md:space-y-6 animate-fade-in-up">

    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
      <div>
        <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 tracking-tight">휴가 관리</h1>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1">휴가를 신청하고 승인 현황을 확인하세요.</p>
      </div>
      <button @click="showModal = true"
        class="w-full sm:w-auto flex items-center justify-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-bold transition-all shadow-sm">
        <Plus class="size-4" />휴가 신청
      </button>
    </div>

    <!-- 연차 잔여 카드 (직원 본인) -->
    <div v-if="balance" class="grid grid-cols-3 gap-3">
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-4 text-center shadow-sm">
        <p class="text-[10px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider mb-1">총 연차</p>
        <p class="text-2xl font-black text-zinc-800 dark:text-zinc-100">{{ balance.total_days }}<span class="text-sm font-bold text-zinc-400 ml-0.5">일</span></p>
      </div>
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-4 text-center shadow-sm">
        <p class="text-[10px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider mb-1">사용</p>
        <p class="text-2xl font-black text-zinc-800 dark:text-zinc-100">{{ balance.used_days }}<span class="text-sm font-bold text-zinc-400 ml-0.5">일</span></p>
      </div>
      <div class="rounded-2xl p-4 text-center shadow-sm"
        :class="balance.remaining_days <= 3 ? 'bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800/50' : 'bg-emerald-50 dark:bg-emerald-900/30 border border-emerald-200 dark:border-emerald-800/50'">
        <p class="text-[10px] font-bold uppercase tracking-wider mb-1"
          :class="balance.remaining_days <= 3 ? 'text-red-400' : 'text-emerald-500'">잔여</p>
        <p class="text-2xl font-black"
          :class="balance.remaining_days <= 3 ? 'text-red-600 dark:text-red-400' : 'text-emerald-600 dark:text-emerald-400'">
          {{ balance.remaining_days }}<span class="text-sm font-bold ml-0.5">일</span>
        </p>
      </div>
    </div>

    <!-- 관리자 탭 -->
    <div v-if="authStore.isAdmin" class="flex p-1 bg-zinc-100 dark:bg-zinc-900/50 rounded-xl w-full sm:w-80">
      <button @click="tab = 'my'" class="flex-1 py-2 text-sm font-bold rounded-lg transition-all"
        :class="tab === 'my' ? 'bg-white dark:bg-zinc-700 text-zinc-900 dark:text-white shadow-sm' : 'text-zinc-500 dark:text-zinc-400'">
        내 신청
      </button>
      <button @click="tab = 'admin'; fetchAll()" class="flex-1 py-2 text-sm font-bold rounded-lg transition-all"
        :class="tab === 'admin' ? 'bg-white dark:bg-zinc-700 text-zinc-900 dark:text-white shadow-sm' : 'text-zinc-500 dark:text-zinc-400'">
        전체 관리
      </button>
      <button @click="tab = 'balances'; fetchBalances()" class="flex-1 py-2 text-sm font-bold rounded-lg transition-all"
        :class="tab === 'balances' ? 'bg-white dark:bg-zinc-700 text-zinc-900 dark:text-white shadow-sm' : 'text-zinc-500 dark:text-zinc-400'">
        연차 관리
      </button>
    </div>

    <!-- 내 신청 목록 -->
    <div v-if="tab === 'my'" class="space-y-3">
      <div v-if="myLeaves.length === 0"
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-10 flex flex-col items-center gap-3 text-center">
        <div class="bg-zinc-50 dark:bg-zinc-700/50 p-4 rounded-full">
          <Palmtree class="size-8 text-zinc-300 dark:text-zinc-500" />
        </div>
        <p class="text-sm font-medium text-zinc-400 dark:text-zinc-500">신청한 휴가가 없습니다.</p>
        <button @click="showModal = true" class="text-xs font-bold text-blue-600 dark:text-blue-400 hover:underline">
          첫 휴가 신청하기 →
        </button>
      </div>

      <div v-for="req in myLeaves" :key="req.id"
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-4 md:p-5 shadow-sm">
        <div class="flex items-start justify-between gap-3">
          <div class="flex-1 space-y-1.5">
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-sm font-bold text-zinc-800 dark:text-zinc-100">{{ req.leave_type_label }}</span>
              <StatusBadge :status="req.status" />
              <span class="text-[10px] font-bold text-zinc-400 bg-zinc-50 dark:bg-zinc-700/50 px-1.5 py-0.5 rounded-full">{{ req.days }}일 차감</span>
            </div>
            <p class="text-xs text-zinc-500 dark:text-zinc-400">{{ formatDate(req.start_date) }}<span v-if="req.start_date !== req.end_date"> ~ {{ formatDate(req.end_date) }}</span></p>
            <p v-if="req.reason" class="text-xs text-zinc-500 dark:text-zinc-400">{{ req.reason }}</p>
            <p v-if="req.admin_comment" class="text-xs text-blue-600 dark:text-blue-400 font-medium">코멘트: {{ req.admin_comment }}</p>
          </div>
          <div v-if="req.status === 'PENDING'">
            <div v-if="cancelConfirmId === req.id" class="flex gap-1.5">
              <button @click="cancelConfirmId = null"
                class="px-3 py-2 text-xs font-bold text-zinc-500 border border-zinc-200 dark:border-zinc-600 rounded-lg hover:bg-zinc-50 dark:hover:bg-zinc-700 transition-colors">
                유지
              </button>
              <button @click="cancelLeave(req.id)"
                class="px-3 py-2 text-xs font-bold text-red-600 dark:text-red-400 border border-red-200 dark:border-red-800/50 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/30 transition-colors">
                취소 확인
              </button>
            </div>
            <button v-else @click="cancelConfirmId = req.id"
              class="px-3 py-2 text-xs font-bold text-zinc-500 dark:text-zinc-400 border border-zinc-200 dark:border-zinc-700 rounded-lg hover:bg-zinc-50 dark:hover:bg-zinc-700 transition-colors">
              취소
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 관리자 전체 목록 -->
    <div v-if="tab === 'admin'" class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl shadow-sm overflow-hidden">
      <p class="sm:hidden text-[10px] text-zinc-400 dark:text-zinc-500 text-right px-3 pt-2">← 좌우로 스크롤하세요</p>
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse whitespace-nowrap">
          <thead>
            <tr class="bg-zinc-50 dark:bg-zinc-900/50 border-b border-zinc-200 dark:border-zinc-700">
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">직원</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">유형</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">기간</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">차감</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">사유</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">상태</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 uppercase tracking-wider">처리</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
            <tr v-if="allLeaves.length === 0">
              <td colspan="7" class="p-8 text-center text-sm text-zinc-400">신청 내역이 없습니다.</td>
            </tr>
            <tr v-for="req in allLeaves" :key="req.id" class="bg-white dark:bg-zinc-800 hover:bg-zinc-50/50 dark:hover:bg-zinc-700/30 transition-colors">
              <td class="p-3 md:p-4 text-sm font-medium text-zinc-800 dark:text-zinc-100">{{ req.user_name }}</td>
              <td class="p-3 md:p-4 text-sm text-zinc-700 dark:text-zinc-300">{{ req.leave_type_label }}</td>
              <td class="p-3 md:p-4 text-sm text-zinc-700 dark:text-zinc-300">{{ formatDate(req.start_date) }}<span v-if="req.start_date !== req.end_date"> ~ {{ formatDate(req.end_date) }}</span></td>
              <td class="p-3 md:p-4 text-sm font-bold text-zinc-700 dark:text-zinc-300">{{ req.days }}일</td>
              <td class="p-3 md:p-4 text-sm text-zinc-500 dark:text-zinc-400 max-w-[160px] truncate">{{ req.reason || '-' }}</td>
              <td class="p-3 md:p-4"><StatusBadge :status="req.status" /></td>
              <td class="p-3 md:p-4">
                <div v-if="req.status === 'PENDING'" class="flex gap-1.5">
                  <button @click="openAction(req, 'approve')"
                    class="px-2.5 py-1.5 text-[11px] font-bold bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-lg hover:bg-emerald-100 transition-colors">승인</button>
                  <button @click="openAction(req, 'reject')"
                    class="px-2.5 py-1.5 text-[11px] font-bold bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 rounded-lg hover:bg-red-100 transition-colors">반려</button>
                </div>
                <span v-else class="text-xs text-zinc-400">-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 연차 관리 탭 (관리자) -->
    <div v-if="tab === 'balances'" class="space-y-3">
      <div class="flex items-center gap-2">
        <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400">연도</label>
        <select v-model="balanceYear" @change="fetchBalances"
          class="px-3 py-1.5 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-sm focus:border-blue-500 outline-none">
          <option v-for="y in balanceYears" :key="y" :value="y">{{ y }}년</option>
        </select>
      </div>
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl shadow-sm overflow-hidden">
        <p class="sm:hidden text-[10px] text-zinc-400 dark:text-zinc-500 text-right px-3 pt-2">← 좌우로 스크롤하세요</p>
        <div class="overflow-x-auto">
          <table class="w-full text-left border-collapse whitespace-nowrap">
            <thead>
              <tr class="bg-zinc-50 dark:bg-zinc-900/50 border-b border-zinc-200 dark:border-zinc-700">
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">직원</th>
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">입사일</th>
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">총 연차</th>
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">사용</th>
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">잔여</th>
                <th class="p-3 md:p-4 text-[10px] font-bold text-zinc-500 uppercase tracking-wider">수정</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
              <tr v-if="allBalances.length === 0">
                <td colspan="6" class="p-8 text-center text-sm text-zinc-400">직원이 없습니다.</td>
              </tr>
              <tr v-for="b in allBalances" :key="b.user_id" class="bg-white dark:bg-zinc-800 hover:bg-zinc-50/50 dark:hover:bg-zinc-700/30 transition-colors">
                <td class="p-3 md:p-4 text-sm font-medium text-zinc-800 dark:text-zinc-100">{{ b.user_name }}</td>
                <td class="p-3 md:p-4 text-sm text-zinc-500 dark:text-zinc-400">{{ b.hire_date ? formatDate(b.hire_date) : '미설정' }}</td>
                <td class="p-3 md:p-4 text-sm font-bold text-zinc-800 dark:text-zinc-100">{{ b.total_days }}일</td>
                <td class="p-3 md:p-4 text-sm text-zinc-700 dark:text-zinc-300">{{ b.used_days }}일</td>
                <td class="p-3 md:p-4">
                  <span class="text-sm font-bold" :class="b.remaining_days <= 3 ? 'text-red-500' : 'text-emerald-600 dark:text-emerald-400'">
                    {{ b.remaining_days }}일
                  </span>
                </td>
                <td class="p-3 md:p-4">
                  <button @click="openBalanceEdit(b)"
                    class="px-2.5 py-1.5 text-[11px] font-bold bg-zinc-50 dark:bg-zinc-700/50 text-zinc-600 dark:text-zinc-400 border border-zinc-200 dark:border-zinc-600 rounded-lg hover:bg-zinc-100 transition-colors">
                    수정
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <!-- 휴가 신청 모달 -->
  <Teleport to="body">
    <div v-if="showModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm">
      <div class="bg-white dark:bg-zinc-800 p-5 rounded-2xl shadow-2xl max-w-md w-full border border-transparent dark:border-zinc-700">
        <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100 mb-4">휴가 신청</h3>
        <form @submit.prevent="submitLeave" class="space-y-3">

          <div class="space-y-1">
            <label class="text-[11px] font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1">휴가 유형</label>
            <select v-model="form.leave_type" required @change="onLeaveTypeChange"
              class="w-full px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none transition-all">
              <option value="ANNUAL">연차</option>
              <option value="HALF_AM">오전반차</option>
              <option value="HALF_PM">오후반차</option>
              <option value="SICK">병가</option>
            </select>
          </div>

          <div v-if="isHalfDay" class="space-y-1">
            <label class="text-[11px] font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1">날짜</label>
            <input v-model="form.start_date" type="date" required :min="today" @change="onDateChange"
              class="w-full px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none transition-all" />
          </div>
          <div v-else class="space-y-2">
            <div class="flex items-center gap-2">
              <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 w-12 shrink-0">시작일</label>
              <input v-model="form.start_date" type="date" required :min="today" @change="onDateChange"
                class="flex-1 min-w-0 px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none" />
            </div>
            <div class="flex items-center gap-2">
              <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 w-12 shrink-0">종료일</label>
              <input v-model="form.end_date" type="date" required :min="form.start_date || today" @change="onDateChange"
                class="flex-1 min-w-0 px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none" />
            </div>
          </div>

          <!-- 차감 일수 미리보기 -->
          <div v-if="previewDays !== null"
            class="flex items-center gap-2 px-3 py-2 bg-blue-50 dark:bg-blue-900/20 border border-blue-100 dark:border-blue-800/50 rounded-xl">
            <CalendarDays class="size-3.5 text-blue-500 shrink-0" />
            <span class="text-xs font-bold text-blue-700 dark:text-blue-300">차감 예정: {{ previewDays }}일</span>
            <span v-if="balance" class="text-xs text-blue-500 dark:text-blue-400 ml-auto">잔여 {{ balance.remaining_days }}일 →
              {{ Math.round((balance.remaining_days - previewDays) * 10) / 10 }}일</span>
          </div>

          <div class="space-y-1">
            <label class="text-[11px] font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1">사유 (선택)</label>
            <textarea v-model="form.reason" rows="2" placeholder="휴가 사유를 입력하세요"
              class="w-full px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 rounded-xl text-[16px] focus:border-blue-500 outline-none transition-all resize-none"></textarea>
          </div>

          <div v-if="modalError" class="p-2.5 rounded-xl bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border border-red-100 text-sm font-bold">
            {{ modalError }}
          </div>

          <div class="flex gap-2 pt-0.5">
            <button type="button" @click="closeModal"
              class="flex-1 py-2.5 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl font-bold text-sm transition-colors">
              취소
            </button>
            <button type="submit" :disabled="isSubmitting"
              class="flex-[2] py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all disabled:opacity-70">
              <Loader2 v-if="isSubmitting" class="size-4 animate-spin" />
              <span v-else>신청하기</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>

  <!-- 승인/반려 모달 -->
  <Teleport to="body">
    <div v-if="actionModal.show" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm">
      <div class="bg-white dark:bg-zinc-800 p-6 rounded-2xl shadow-2xl max-w-sm w-full border border-transparent dark:border-zinc-700">
        <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100 mb-1">
          {{ actionModal.type === 'approve' ? '승인하기' : '반려하기' }}
        </h3>
        <p class="text-sm text-zinc-500 dark:text-zinc-400 mb-4">
          <strong class="text-zinc-700 dark:text-zinc-300">{{ actionModal.req?.user_name }}</strong>님의
          {{ actionModal.req?.leave_type_label }} ({{ formatDate(actionModal.req?.start_date) }}) · {{ actionModal.req?.days }}일 차감
        </p>
        <textarea v-model="actionModal.comment" rows="2" placeholder="코멘트 (선택)"
          class="w-full px-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 rounded-xl text-[16px] md:text-sm focus:border-blue-500 outline-none transition-all resize-none mb-4"></textarea>
        <div class="flex gap-2">
          <button @click="actionModal.show = false"
            class="flex-1 py-2.5 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl font-bold text-sm transition-colors">취소</button>
          <button @click="submitAction" :disabled="isSubmitting"
            class="flex-[2] py-2.5 rounded-xl font-bold text-sm text-white flex items-center justify-center gap-2 disabled:opacity-70 transition-all"
            :class="actionModal.type === 'approve' ? 'bg-emerald-600 hover:bg-emerald-700' : 'bg-red-500 hover:bg-red-600'">
            <Loader2 v-if="isSubmitting" class="size-4 animate-spin" />
            <span v-else>{{ actionModal.type === 'approve' ? '승인' : '반려' }}</span>
          </button>
        </div>
      </div>
    </div>
  </Teleport>

  <!-- 연차 수정 모달 -->
  <Teleport to="body">
    <div v-if="balanceEdit.show" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm">
      <div class="bg-white dark:bg-zinc-800 p-5 rounded-2xl shadow-2xl max-w-xs w-full border border-transparent dark:border-zinc-700">
        <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100 mb-1">연차 수정</h3>
        <p class="text-sm text-zinc-500 dark:text-zinc-400 mb-4">{{ balanceEdit.user_name }} · {{ balanceYear }}년</p>
        <div class="flex items-center gap-2 mb-4">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 w-16 shrink-0">총 연차</label>
          <input v-model.number="balanceEdit.total_days" type="number" min="0" max="25" step="0.5"
            class="flex-1 px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none" />
          <span class="text-sm text-zinc-500">일</span>
        </div>
        <div class="flex gap-2">
          <button @click="balanceEdit.show = false"
            class="flex-1 py-2.5 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl font-bold text-sm transition-colors">취소</button>
          <button @click="saveBalance" :disabled="isSubmitting"
            class="flex-[2] py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all disabled:opacity-70">
            <Loader2 v-if="isSubmitting" class="size-4 animate-spin" />
            <span v-else>저장</span>
          </button>
        </div>
      </div>
    </div>
  </Teleport>

  <!-- 토스트 -->
  <Transition name="toast">
    <div v-if="toast.show"
      class="fixed bottom-[max(24px,env(safe-area-inset-bottom))] right-6 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-bold text-white flex items-center gap-2"
      :class="toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'">
      {{ toast.message }}
    </div>
  </Transition>
</template>

<script setup>
import { ref, reactive, computed, onMounted, defineComponent, h } from 'vue';
import { Plus, Loader2, Palmtree, CalendarDays } from 'lucide-vue-next';
import { useAuthStore } from '@/stores/auth';
import http from '@/api/axios';

const authStore = useAuthStore();
const tab = ref('my');
const myLeaves = ref([]);
const allLeaves = ref([]);
const allBalances = ref([]);
const balance = ref(null);
const showModal = ref(false);
const isSubmitting = ref(false);
const modalError = ref('');
const cancelConfirmId = ref(null);
const previewDays = ref(null);
const toast = ref({ show: false, message: '', type: 'success' });

const today = new Date().toISOString().split('T')[0];
const thisYear = new Date().getFullYear();
const form = reactive({ leave_type: 'ANNUAL', start_date: '', end_date: '', reason: '' });
const actionModal = reactive({ show: false, type: 'approve', req: null, comment: '' });
const balanceEdit = reactive({ show: false, user_id: null, user_name: '', total_days: 15 });
const balanceYear = ref(thisYear);
const balanceYears = Array.from({ length: 3 }, (_, i) => thisYear - i);

const isHalfDay = computed(() => form.leave_type === 'HALF_AM' || form.leave_type === 'HALF_PM');

const onLeaveTypeChange = () => {
  if (isHalfDay.value) {
    form.end_date = form.start_date;
    previewDays.value = form.start_date ? 0.5 : null;
  } else {
    onDateChange();
  }
};

const onDateChange = async () => {
  if (isHalfDay.value) {
    previewDays.value = form.start_date ? 0.5 : null;
    return;
  }
  const s = form.start_date;
  const e = form.end_date || form.start_date;
  if (!s) { previewDays.value = null; return; }
  try {
    const res = await http.get('/api/leave/calc-days', { params: { start: s, end: e || s, leave_type: form.leave_type } });
    previewDays.value = res.data.days;
  } catch { previewDays.value = null; }
};

const formatDate = (dateStr) => {
  if (!dateStr) return '';
  const [y, m, d] = dateStr.split('-');
  return `${y}년 ${parseInt(m)}월 ${parseInt(d)}일`;
};

const StatusBadge = defineComponent({
  props: ['status'],
  setup(props) {
    return () => {
      const map = {
        PENDING:  { label: '대기중', cls: 'bg-yellow-50 dark:bg-yellow-900/30 text-yellow-600 dark:text-yellow-400 border-yellow-200 dark:border-yellow-800/50' },
        APPROVED: { label: '승인',   cls: 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800/50' },
        REJECTED: { label: '반려',   cls: 'bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border-red-200 dark:border-red-800/50' },
      };
      const { label, cls } = map[props.status] || { label: props.status, cls: '' };
      return h('span', { class: `px-2 py-0.5 text-[10px] font-bold rounded-full border ${cls}` }, label);
    };
  },
});

const showToast = (message, type = 'success') => {
  toast.value = { show: true, message, type };
  setTimeout(() => { toast.value.show = false; }, 3000);
};

const fetchMy = async () => {
  try {
    const res = await http.get('/api/leave/my');
    myLeaves.value = res.data;
  } catch { /* ignore */ }
};

const fetchBalance = async () => {
  try {
    const res = await http.get('/api/leave/my/balance');
    balance.value = res.data;
  } catch { /* ignore */ }
};

const fetchAll = async () => {
  try {
    const res = await http.get('/api/leave/admin/all');
    allLeaves.value = res.data;
  } catch { /* ignore */ }
};

const fetchBalances = async () => {
  try {
    const res = await http.get('/api/leave/admin/balances', { params: { year: balanceYear.value } });
    allBalances.value = res.data;
  } catch { /* ignore */ }
};

const closeModal = () => {
  showModal.value = false;
  modalError.value = '';
  previewDays.value = null;
  Object.assign(form, { leave_type: 'ANNUAL', start_date: '', end_date: '', reason: '' });
};

const submitLeave = async () => {
  const payload = { ...form };
  if (isHalfDay.value) payload.end_date = form.start_date;
  isSubmitting.value = true;
  modalError.value = '';
  try {
    await http.post('/api/leave/request', payload);
    closeModal();
    await Promise.all([fetchMy(), fetchBalance()]);
    showToast('휴가 신청이 완료되었습니다.');
  } catch (e) {
    modalError.value = e.response?.data?.detail || '오류가 발생했습니다.';
  } finally {
    isSubmitting.value = false;
  }
};

const cancelLeave = async (id) => {
  try {
    await http.delete(`/api/leave/${id}`);
    cancelConfirmId.value = null;
    await Promise.all([fetchMy(), fetchBalance()]);
    showToast('신청이 취소되었습니다.');
  } catch (e) {
    showToast(e.response?.data?.detail || '취소 중 오류가 발생했습니다.', 'error');
  }
};

const openAction = (req, type) => {
  actionModal.req = req;
  actionModal.type = type;
  actionModal.comment = '';
  actionModal.show = true;
};

const submitAction = async () => {
  isSubmitting.value = true;
  try {
    await http.patch(`/api/leave/admin/${actionModal.req.id}/${actionModal.type}`, { admin_comment: actionModal.comment || null });
    actionModal.show = false;
    await fetchAll();
    showToast(actionModal.type === 'approve' ? '승인되었습니다.' : '반려되었습니다.');
  } catch (e) {
    showToast(e.response?.data?.detail || '처리 중 오류가 발생했습니다.', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

const openBalanceEdit = (b) => {
  balanceEdit.show = true;
  balanceEdit.user_id = b.user_id;
  balanceEdit.user_name = b.user_name;
  balanceEdit.total_days = b.total_days;
};

const saveBalance = async () => {
  isSubmitting.value = true;
  try {
    await http.patch(`/api/leave/admin/balance/${balanceEdit.user_id}`, { total_days: balanceEdit.total_days }, { params: { year: balanceYear.value } });
    balanceEdit.show = false;
    await fetchBalances();
    showToast('연차가 수정되었습니다.');
  } catch (e) {
    showToast(e.response?.data?.detail || '수정에 실패했습니다.', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(() => {
  fetchMy();
  fetchBalance();
});
</script>

<style scoped>
.animate-fade-in-up { animation: fadeInUp 0.4s ease-out forwards; }
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to   { opacity: 1; transform: translateY(0); }
}
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }
</style>
