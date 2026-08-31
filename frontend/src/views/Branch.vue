<template>
  <div class="max-w-5xl mx-auto space-y-6 animate-fade-in-up">

    <!-- 헤더 -->
    <div>
      <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100">사업장 관리</h1>
      <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1">사업장 정보 및 소속 직원을 관리합니다.</p>
    </div>

    <!-- 로딩 -->
    <div v-if="isLoading" class="flex items-center justify-center py-20">
      <div class="size-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
    </div>

    <template v-else>
      <!-- 사업장 정보 카드 -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
        <div v-for="stat in stats" :key="stat.label"
          class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-4 md:p-5 rounded-xl shadow-sm">
          <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider mb-1">{{ stat.label }}</p>
          <p class="text-sm md:text-base font-bold text-zinc-800 dark:text-zinc-100 truncate">{{ stat.value }}</p>
        </div>
      </div>

      <!-- 초대 코드 섹션 -->
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl shadow-sm p-5 md:p-6">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 class="text-sm font-bold text-zinc-700 dark:text-zinc-300 mb-1">초대 코드</h2>
            <p class="text-xs text-zinc-400 dark:text-zinc-500">이 코드를 공유하면 새 직원이 사업장에 가입할 수 있습니다.</p>
          </div>
          <div class="flex items-center gap-3">
            <span class="font-mono text-lg font-black text-blue-600 dark:text-blue-400 tracking-widest bg-blue-50 dark:bg-blue-900/30 px-4 py-2 rounded-lg border border-blue-200 dark:border-blue-800/50">
              {{ branchInfo.invite_code }}
            </span>
            <button @click="copyInviteCode"
              class="p-2 rounded-lg bg-zinc-100 dark:bg-zinc-700 hover:bg-zinc-200 dark:hover:bg-zinc-600 transition-colors text-zinc-500 dark:text-zinc-400" title="복사">
              <Copy class="size-4" />
            </button>
            <button @click="showRegenModal = true"
              class="px-4 py-2 text-xs font-bold bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 border border-red-200 dark:border-red-800/50 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors">
              재발급
            </button>
          </div>
        </div>
      </div>

      <!-- 출퇴근 위치 설정 섹션 -->
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl shadow-sm p-4 md:p-5">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-sm font-bold text-zinc-700 dark:text-zinc-300 mb-1">출퇴근 위치 설정</h2>
            <p v-if="hasLocation" class="text-xs text-zinc-500 dark:text-zinc-400">
              반경 {{ branchInfo.radius }}m 이내에서만 출퇴근 가능
              <span class="ml-2 text-emerald-600 dark:text-emerald-400 font-medium">● 설정됨</span>
            </p>
            <p v-else class="text-xs text-zinc-500 dark:text-zinc-400">
              위치 미설정 시 어디서든 출퇴근 가능
              <span class="ml-2 text-zinc-400 font-medium">● 미설정</span>
            </p>
          </div>
          <button @click="openLocationModal"
            class="text-xs px-3 py-1.5 rounded-lg bg-zinc-100 dark:bg-zinc-700 text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200 dark:hover:bg-zinc-600 transition-colors font-medium">
            {{ hasLocation ? '위치 수정' : '위치 설정' }}
          </button>
        </div>
      </div>

      <!-- 근무 시간 설정 섹션 -->
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl shadow-sm p-4 md:p-5">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-sm font-bold text-zinc-700 dark:text-zinc-300 mb-1">근무 시간 설정</h2>
            <p class="text-xs text-zinc-500 dark:text-zinc-400">
              출근 기준: <span class="font-medium text-zinc-700 dark:text-zinc-300">{{ branchInfo.work_start_time || '09:00' }}</span>
              &nbsp;/&nbsp; 퇴근 기준: <span class="font-medium text-zinc-700 dark:text-zinc-300">{{ branchInfo.work_end_time || '18:00' }}</span>
              <span class="ml-2 text-amber-500 font-medium">● 지각/조퇴 자동 감지 기준</span>
            </p>
          </div>
          <button @click="showScheduleModal = true"
            class="text-xs px-3 py-1.5 rounded-lg bg-zinc-100 dark:bg-zinc-700 text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200 dark:hover:bg-zinc-600 transition-colors font-medium">
            시간 수정
          </button>
        </div>
      </div>

      <!-- 직원 목록 -->
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl shadow-sm overflow-hidden">
        <div class="p-4 md:p-5 border-b border-zinc-200 dark:border-zinc-700 flex items-center justify-between">
          <h2 class="text-sm font-bold text-zinc-700 dark:text-zinc-300">소속 직원 ({{ members.length }}명)</h2>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-left whitespace-nowrap">
            <thead>
              <tr class="bg-zinc-50 dark:bg-zinc-900/50 border-b border-zinc-200 dark:border-zinc-700">
                <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">직원 정보</th>
                <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">부서 / 직급</th>
                <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">가입 방식</th>
                <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">권한</th>
                <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">관리</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
              <tr v-for="member in members" :key="member.id"
                class="bg-white dark:bg-zinc-800 hover:bg-zinc-50/50 dark:hover:bg-zinc-700/30 transition-colors">
                <td class="p-3 md:p-4">
                  <div class="flex items-center gap-3">
                    <div class="size-9 rounded-full bg-zinc-100 dark:bg-zinc-700 border border-zinc-200 dark:border-zinc-600 flex items-center justify-center overflow-hidden shrink-0">
                      <img v-if="member.picture" :src="resolveProfilePicture(member.picture)" class="size-full object-cover" referrerpolicy="no-referrer" />
                      <span v-else class="text-xs font-bold text-zinc-500">{{ member.name.charAt(0) }}</span>
                    </div>
                    <div>
                      <p class="text-sm font-bold text-zinc-800 dark:text-zinc-100">{{ member.name }}</p>
                      <p class="text-xs text-zinc-400 dark:text-zinc-500">{{ member.email }}</p>
                    </div>
                  </div>
                </td>
                <td class="p-3 md:p-4">
                  <p class="text-xs font-medium text-zinc-700 dark:text-zinc-300">{{ member.department || '미지정' }}</p>
                  <p class="text-[11px] text-zinc-400 dark:text-zinc-500">{{ member.position || '사원' }}</p>
                </td>
                <td class="p-3 md:p-4">
                  <span class="text-xs font-medium px-2 py-1 rounded-full"
                    :class="member.auth_provider === 'GOOGLE'
                      ? 'bg-orange-50 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400'
                      : 'bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-400'">
                    {{ member.auth_provider === 'GOOGLE' ? 'Google' : '로컬' }}
                  </span>
                </td>
                <td class="p-3 md:p-4">
                  <span class="text-xs font-bold px-2 py-1 rounded-full border"
                    :class="member.role === 'ADMIN'
                      ? 'bg-purple-50 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400 border-purple-200 dark:border-purple-800/50'
                      : 'bg-zinc-100 dark:bg-zinc-700/50 text-zinc-500 dark:text-zinc-400 border-zinc-200 dark:border-zinc-600'">
                    {{ member.role === 'ADMIN' ? '관리자' : '일반 직원' }}
                  </span>
                </td>
                <td class="p-3 md:p-4">
                  <div class="flex items-center gap-2">
                    <button
                      @click="openEditModal(member)"
                      class="text-xs px-3 py-1.5 rounded-lg font-bold border transition-colors bg-zinc-50 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 border-zinc-200 dark:border-zinc-600 hover:bg-zinc-100 dark:hover:bg-zinc-600">
                      편집
                    </button>
                    <button
                      @click="confirmRoleChange(member)"
                      :disabled="member.id === currentUserId"
                      class="text-xs px-3 py-1.5 rounded-lg font-bold border transition-colors"
                      :class="member.id === currentUserId
                        ? 'opacity-40 cursor-not-allowed bg-zinc-100 dark:bg-zinc-700 text-zinc-400 border-zinc-200 dark:border-zinc-600'
                        : 'bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-800/50 hover:bg-blue-100 dark:hover:bg-blue-900/40'">
                      {{ member.role === 'ADMIN' ? '일반으로' : '관리자로' }}
                    </button>
                    <button
                      @click="confirmRemove(member)"
                      :disabled="member.id === currentUserId"
                      class="text-xs px-3 py-1.5 rounded-lg font-bold border transition-colors"
                      :class="member.id === currentUserId
                        ? 'opacity-40 cursor-not-allowed bg-zinc-100 dark:bg-zinc-700 text-zinc-400 border-zinc-200 dark:border-zinc-600'
                        : 'bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 border-red-200 dark:border-red-800/50 hover:bg-red-100 dark:hover:bg-red-900/40'">
                      강퇴
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- 직원 편집 모달 -->
    <div v-if="editTarget" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center gap-3">
          <div class="p-2.5 bg-blue-50 dark:bg-blue-900/20 rounded-full">
            <ShieldCheck class="size-5 text-blue-500" />
          </div>
          <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">직원 정보 편집</h3>
        </div>
        <p class="text-sm font-medium text-zinc-600 dark:text-zinc-400">{{ editTarget.name }} · {{ editTarget.email }}</p>

        <div class="space-y-3">
          <div>
            <label class="block text-xs font-bold text-zinc-500 dark:text-zinc-400 mb-1">권한</label>
            <select v-model="editForm.role"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="USER">일반 직원</option>
              <option value="ADMIN">관리자</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-zinc-500 dark:text-zinc-400 mb-1">부서</label>
            <input v-model="editForm.department" type="text" placeholder="예: 개발팀"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="block text-xs font-bold text-zinc-500 dark:text-zinc-400 mb-1">직급</label>
            <input v-model="editForm.position" type="text" placeholder="예: 시니어 엔지니어"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="block text-xs font-bold text-zinc-500 dark:text-zinc-400 mb-1">입사일 <span class="text-zinc-400 font-normal">(연차 자동 계산)</span></label>
            <input v-model="editForm.hire_date" type="date"
              class="w-full px-3 py-2 text-[16px] rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>

        <div class="flex gap-3 pt-2">
          <button @click="editTarget = null"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="handleEdit" :disabled="isProcessing"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50">
            {{ isProcessing ? '저장 중...' : '저장' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 초대 코드 재발급 확인 모달 -->
    <div v-if="showRegenModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center gap-3">
          <div class="p-2.5 bg-red-50 dark:bg-red-900/20 rounded-full">
            <AlertTriangle class="size-5 text-red-500" />
          </div>
          <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">초대 코드 재발급</h3>
        </div>
        <p class="text-sm text-zinc-500 dark:text-zinc-400">기존 코드는 즉시 무효화됩니다. 새 코드로 교체하시겠습니까?</p>
        <div class="flex gap-3 pt-2">
          <button @click="showRegenModal = false"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="handleRegenerate" :disabled="isRegenerating"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-red-600 hover:bg-red-700 text-white transition-colors disabled:opacity-50">
            {{ isRegenerating ? '처리 중...' : '재발급' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 권한 변경 확인 모달 -->
    <div v-if="roleTarget" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center gap-3">
          <div class="p-2.5 bg-blue-50 dark:bg-blue-900/20 rounded-full">
            <ShieldCheck class="size-5 text-blue-500" />
          </div>
          <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">권한 변경</h3>
        </div>
        <p class="text-sm text-zinc-500 dark:text-zinc-400">
          <span class="font-bold text-zinc-700 dark:text-zinc-300">{{ roleTarget?.name }}</span> 님의 권한을
          <span class="font-bold" :class="roleTarget?.role === 'ADMIN' ? 'text-zinc-600' : 'text-purple-600'">
            {{ roleTarget?.role === 'ADMIN' ? '일반 직원' : '관리자' }}
          </span>으로 변경하시겠습니까?
        </p>
        <div class="flex gap-3 pt-2">
          <button @click="roleTarget = null"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="handleRoleChange" :disabled="isProcessing"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50">
            {{ isProcessing ? '처리 중...' : '변경' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 강퇴 확인 모달 -->
    <div v-if="removeTarget" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center gap-3">
          <div class="p-2.5 bg-red-50 dark:bg-red-900/20 rounded-full">
            <AlertTriangle class="size-5 text-red-500" />
          </div>
          <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">직원 강퇴</h3>
        </div>
        <p class="text-sm text-zinc-500 dark:text-zinc-400">
          <span class="font-bold text-zinc-700 dark:text-zinc-300">{{ removeTarget?.name }}</span> 님을 사업장에서 제거합니다. 이 작업은 되돌릴 수 없습니다.
        </p>
        <div class="flex gap-3 pt-2">
          <button @click="removeTarget = null"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="handleRemove" :disabled="isProcessing"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-red-600 hover:bg-red-700 text-white transition-colors disabled:opacity-50">
            {{ isProcessing ? '처리 중...' : '강퇴' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 근무 시간 설정 모달 -->
    <div v-if="showScheduleModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">근무 시간 설정</h3>
          <button @click="showScheduleModal = false" class="text-zinc-400 hover:text-zinc-600 dark:hover:text-zinc-200">
            <X class="size-5" />
          </button>
        </div>
        <p class="text-xs text-zinc-500 dark:text-zinc-400">설정한 시간 기준으로 지각/조퇴를 자동 감지합니다.</p>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase mb-1 block">출근 기준 시간</label>
            <input type="time" v-model="scheduleForm.work_start_time"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase mb-1 block">퇴근 기준 시간</label>
            <input type="time" v-model="scheduleForm.work_end_time"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>
        <div class="flex gap-3 pt-2">
          <button @click="showScheduleModal = false"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="saveSchedule" :disabled="isSavingSchedule"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50">
            {{ isSavingSchedule ? '저장 중...' : '저장' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 위치 설정 모달 -->
    <div v-if="showLocationModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-lg p-6 space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">출퇴근 위치 설정</h3>
            <p class="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">지도를 클릭하거나 현재 위치를 사용하세요.</p>
          </div>
          <button @click="showLocationModal = false" class="text-zinc-400 hover:text-zinc-600 dark:hover:text-zinc-200">
            <X class="size-5" />
          </button>
        </div>

        <!-- 주소 검색 -->
        <div class="relative">
          <div class="flex gap-2">
            <div class="relative flex-1">
              <Search class="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
              <input
                v-model="addressQuery"
                @keydown.enter="searchAddress"
                @input="addressResults = []"
                type="text"
                placeholder="주소 검색 (예: 강남구 테헤란로 427)"
                class="w-full pl-9 pr-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <button @click="searchAddress" :disabled="isSearching"
              class="px-3 py-2 text-sm font-medium rounded-lg bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50 shrink-0">
              {{ isSearching ? '검색 중' : '검색' }}
            </button>
          </div>
          <!-- 검색 결과 드롭다운 -->
          <div v-if="addressResults.length > 0"
            class="absolute w-full mt-1 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl shadow-lg overflow-hidden" style="z-index: 1001">
            <button v-for="(r, i) in addressResults" :key="i" @click="selectAddress(r)"
              class="w-full text-left px-4 py-2.5 text-sm text-zinc-700 dark:text-zinc-300 hover:bg-zinc-50 dark:hover:bg-zinc-700 transition-colors border-b border-zinc-100 dark:border-zinc-700/50 last:border-0">
              {{ r.display_name }}
            </button>
          </div>
          <p v-if="searchError" class="text-xs text-red-500 mt-1">{{ searchError }}</p>
        </div>

        <!-- 지도 영역 -->
        <div ref="mapContainer" class="w-full h-60 rounded-xl overflow-hidden border border-zinc-200 dark:border-zinc-700 bg-zinc-100"></div>

        <!-- 선택된 위치 표시 -->
        <div v-if="locationForm.latitude && locationForm.longitude"
          class="flex items-center gap-2 text-xs text-zinc-500 dark:text-zinc-400 bg-zinc-50 dark:bg-zinc-800 rounded-lg px-3 py-2">
          <MapPin class="size-3.5 shrink-0 text-blue-500" />
          <span>{{ Number(locationForm.latitude).toFixed(6) }}, {{ Number(locationForm.longitude).toFixed(6) }}</span>
        </div>
        <div v-else class="text-xs text-zinc-400 dark:text-zinc-500 text-center py-1">
          주소를 검색하거나 지도를 클릭하여 위치를 선택하세요
        </div>

        <!-- 반경 슬라이더 -->
        <div>
          <div class="flex items-center justify-between mb-1.5">
            <label class="text-xs font-medium text-zinc-600 dark:text-zinc-400">허용 반경</label>
            <span class="text-xs font-bold text-blue-600 dark:text-blue-400">{{ locationForm.radius }}m</span>
          </div>
          <input v-model.number="locationForm.radius" @input="updateMapCircle" type="range" min="50" max="2000" step="50"
            class="w-full accent-blue-600" />
          <div class="flex justify-between text-[10px] text-zinc-400 mt-0.5">
            <span>50m</span><span>2,000m</span>
          </div>
        </div>

        <!-- 버튼 -->
        <div class="flex gap-2 pt-1">
          <button @click="useCurrentLocation" :disabled="isLocating"
            class="flex-1 py-2.5 text-sm font-medium rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors disabled:opacity-50">
            {{ isLocating ? '위치 가져오는 중...' : '현재 위치' }}
          </button>
          <button v-if="hasLocation" @click="deleteLocation"
            class="py-2.5 px-3 text-sm font-bold rounded-xl bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors">
            해제
          </button>
          <button @click="saveLocation" :disabled="isSavingLocation || !locationForm.latitude || !locationForm.longitude"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50">
            {{ isSavingLocation ? '저장 중...' : '저장' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 토스트 알림 -->
    <Transition name="toast">
      <div v-if="toast.show"
        class="fixed bottom-6 right-6 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-bold text-white flex items-center gap-2"
        :class="toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'">
        <CheckCircle v-if="toast.type === 'success'" class="size-4" />
        <AlertTriangle v-else class="size-4" />
        {{ toast.message }}
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue';
import { Copy, AlertTriangle, ShieldCheck, CheckCircle, X, MapPin, Search } from 'lucide-vue-next';
import http from '@/api/axios';
import { useAuthStore } from '@/stores/auth';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
// Leaflet 기본 마커 아이콘 경로 수정
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: new URL('leaflet/dist/images/marker-icon-2x.png', import.meta.url).href,
  iconUrl: new URL('leaflet/dist/images/marker-icon.png', import.meta.url).href,
  shadowUrl: new URL('leaflet/dist/images/marker-shadow.png', import.meta.url).href,
});

const authStore = useAuthStore();
const currentUserId = computed(() => parseInt(authStore.userId));

const isLoading = ref(true);
const isRegenerating = ref(false);
const isProcessing = ref(false);

const branchInfo = ref({});
const members = ref([]);

const showRegenModal = ref(false);
const roleTarget = ref(null);
const removeTarget = ref(null);
const editTarget = ref(null);
const editForm = ref({ role: 'USER', department: '', position: '', hire_date: '' });

const showScheduleModal = ref(false);
const isSavingSchedule = ref(false);
const scheduleForm = ref({ work_start_time: '09:00', work_end_time: '18:00' });

const toast = ref({ show: false, message: '', type: 'success' });

const stats = computed(() => [
  { label: '사업장명', value: branchInfo.value.name || '-' },
  { label: '사업장 ID', value: branchInfo.value.id?.slice(0, 8) + '...' || '-' },
  { label: '전체 직원', value: `${branchInfo.value.member_count ?? '-'}명` },
  { label: '개설일', value: branchInfo.value.created_at || '-' },
]);

const resolveProfilePicture = (picture) => {
  if (!picture) return null;
  if (!picture.startsWith('http')) {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '';
    return `${baseUrl}${picture}`;
  }
  return picture;
};

const showToast = (message, type = 'success') => {
  toast.value = { show: true, message, type };
  setTimeout(() => { toast.value.show = false; }, 3000);
};

const fetchData = async () => {
  isLoading.value = true;
  try {
    const [branchRes, membersRes] = await Promise.all([
      http.get('/api/admin/branch'),
      http.get('/api/admin/branch/members'),
    ]);
    branchInfo.value = branchRes.data;
    members.value = membersRes.data;
    scheduleForm.value.work_start_time = branchRes.data.work_start_time || '09:00';
    scheduleForm.value.work_end_time = branchRes.data.work_end_time || '18:00';
  } catch (e) {
    showToast('데이터를 불러오는데 실패했습니다.', 'error');
  } finally {
    isLoading.value = false;
  }
};

const copyInviteCode = async () => {
  await navigator.clipboard.writeText(branchInfo.value.invite_code);
  showToast('초대 코드가 복사되었습니다.');
};

const handleRegenerate = async () => {
  isRegenerating.value = true;
  try {
    const res = await http.post('/api/admin/branch/invite-code/regenerate');
    branchInfo.value.invite_code = res.data.invite_code;
    showRegenModal.value = false;
    showToast('초대 코드가 재발급되었습니다.');
  } catch {
    showToast('재발급에 실패했습니다.', 'error');
  } finally {
    isRegenerating.value = false;
  }
};

const openEditModal = (member) => {
  editTarget.value = { ...member };
  editForm.value = { role: member.role, department: member.department, position: member.position, hire_date: member.hire_date || '' };
};

const handleEdit = async () => {
  isProcessing.value = true;
  try {
    const res = await http.patch(`/api/admin/branch/members/${editTarget.value.id}`, editForm.value);
    const target = members.value.find(m => m.id === editTarget.value.id);
    if (target) {
      target.role = res.data.role;
      target.department = res.data.department;
      target.position = res.data.position;
    }
    showToast(`${editTarget.value.name} 님의 정보가 수정되었습니다.`);
    editTarget.value = null;
  } catch {
    showToast('수정에 실패했습니다.', 'error');
  } finally {
    isProcessing.value = false;
  }
};

const confirmRoleChange = (member) => { roleTarget.value = { ...member }; };
const confirmRemove = (member) => { removeTarget.value = { ...member }; };

const handleRoleChange = async () => {
  isProcessing.value = true;
  const newRole = roleTarget.value.role === 'ADMIN' ? 'USER' : 'ADMIN';
  try {
    await http.patch(`/api/admin/branch/members/${roleTarget.value.id}/role`, { role: newRole });
    const target = members.value.find(m => m.id === roleTarget.value.id);
    if (target) target.role = newRole;
    showToast(`${roleTarget.value.name} 님의 권한이 변경되었습니다.`);
    roleTarget.value = null;
  } catch {
    showToast('권한 변경에 실패했습니다.', 'error');
  } finally {
    isProcessing.value = false;
  }
};

const handleRemove = async () => {
  isProcessing.value = true;
  try {
    await http.delete(`/api/admin/branch/members/${removeTarget.value.id}`);
    members.value = members.value.filter(m => m.id !== removeTarget.value.id);
    branchInfo.value.member_count = (branchInfo.value.member_count || 1) - 1;
    showToast(`${removeTarget.value.name} 님이 제거되었습니다.`);
    removeTarget.value = null;
  } catch {
    showToast('강퇴 처리에 실패했습니다.', 'error');
  } finally {
    isProcessing.value = false;
  }
};

// 위치 설정
const showLocationModal = ref(false);
const locationForm = ref({ latitude: '', longitude: '', radius: 300 });
const isLocating = ref(false);
const isSavingLocation = ref(false);
const mapContainer = ref(null);
let leafletMap = null;
let leafletMarker = null;
let leafletCircle = null;

const hasLocation = computed(() => branchInfo.value.latitude != null);

// 주소 검색
const addressQuery = ref('');
const addressResults = ref([]);
const isSearching = ref(false);
const searchError = ref('');

const searchAddress = async () => {
  if (!addressQuery.value.trim()) return;
  isSearching.value = true;
  searchError.value = '';
  addressResults.value = [];
  try {
    const res = await http.get('/api/admin/geocode', { params: { q: addressQuery.value } });
    if (res.data.length === 0) searchError.value = '검색 결과가 없습니다. 다른 주소로 시도해보세요.';
    else addressResults.value = res.data;
  } catch {
    searchError.value = '검색에 실패했습니다. 잠시 후 다시 시도해주세요.';
  } finally {
    isSearching.value = false;
  }
};

const selectAddress = (result) => {
  const lat = parseFloat(result.lat);
  const lng = parseFloat(result.lon);
  locationForm.value.latitude = lat;
  locationForm.value.longitude = lng;
  addressResults.value = [];
  addressQuery.value = result.display_name;
  placeMarker(lat, lng);
};

const DEFAULT_CENTER = [37.5665, 126.9780]; // 서울 기본값

const initMap = (lat, lng) => {
  if (leafletMap) {
    leafletMap.remove();
    leafletMap = null;
    leafletMarker = null;
    leafletCircle = null;
  }
  const center = lat && lng ? [lat, lng] : DEFAULT_CENTER;
  leafletMap = L.map(mapContainer.value, { zoomControl: true }).setView(center, lat && lng ? 16 : 12);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 19,
  }).addTo(leafletMap);

  if (lat && lng) placeMarker(lat, lng);

  leafletMap.on('click', (e) => {
    locationForm.value.latitude = e.latlng.lat;
    locationForm.value.longitude = e.latlng.lng;
    placeMarker(e.latlng.lat, e.latlng.lng);
  });
};

const placeMarker = (lat, lng) => {
  if (leafletMarker) leafletMarker.remove();
  if (leafletCircle) leafletCircle.remove();
  leafletMarker = L.marker([lat, lng]).addTo(leafletMap);
  leafletCircle = L.circle([lat, lng], {
    radius: locationForm.value.radius,
    color: '#3b82f6',
    fillColor: '#3b82f6',
    fillOpacity: 0.15,
    weight: 2,
  }).addTo(leafletMap);
  leafletMap.setView([lat, lng], 16);
};

const updateMapCircle = () => {
  if (!leafletCircle || !locationForm.value.latitude) return;
  leafletCircle.setRadius(locationForm.value.radius);
};

const openLocationModal = async () => {
  locationForm.value = {
    latitude: branchInfo.value.latitude ?? '',
    longitude: branchInfo.value.longitude ?? '',
    radius: branchInfo.value.radius ?? 300,
  };
  showLocationModal.value = true;
  await nextTick();
  initMap(locationForm.value.latitude || null, locationForm.value.longitude || null);
};

const useCurrentLocation = () => {
  if (!navigator.geolocation) {
    showToast('GPS를 지원하지 않는 브라우저입니다.', 'error');
    return;
  }
  isLocating.value = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      locationForm.value.latitude = pos.coords.latitude;
      locationForm.value.longitude = pos.coords.longitude;
      placeMarker(pos.coords.latitude, pos.coords.longitude);
      isLocating.value = false;
    },
    () => {
      showToast('위치를 가져오지 못했습니다. 권한을 확인해주세요.', 'error');
      isLocating.value = false;
    },
    { timeout: 10000, enableHighAccuracy: true }
  );
};

const saveSchedule = async () => {
  isSavingSchedule.value = true;
  try {
    await http.patch('/api/admin/branch/schedule', scheduleForm.value);
    branchInfo.value.work_start_time = scheduleForm.value.work_start_time;
    branchInfo.value.work_end_time = scheduleForm.value.work_end_time;
    showScheduleModal.value = false;
    showToast('근무 시간이 저장되었습니다.');
  } catch {
    showToast('저장에 실패했습니다.', 'error');
  } finally {
    isSavingSchedule.value = false;
  }
};

const saveLocation = async () => {
  isSavingLocation.value = true;
  try {
    await http.patch('/api/admin/branch/location', {
      latitude: parseFloat(locationForm.value.latitude),
      longitude: parseFloat(locationForm.value.longitude),
      radius: parseInt(locationForm.value.radius),
    });
    branchInfo.value.latitude = parseFloat(locationForm.value.latitude);
    branchInfo.value.longitude = parseFloat(locationForm.value.longitude);
    branchInfo.value.radius = parseInt(locationForm.value.radius);
    showLocationModal.value = false;
    if (leafletMap) { leafletMap.remove(); leafletMap = null; }
    showToast('사업장 위치가 저장되었습니다.');
  } catch {
    showToast('위치 저장에 실패했습니다.', 'error');
  } finally {
    isSavingLocation.value = false;
  }
};

const deleteLocation = async () => {
  try {
    await http.delete('/api/admin/branch/location');
    branchInfo.value.latitude = null;
    branchInfo.value.longitude = null;
    branchInfo.value.radius = 300;
    showLocationModal.value = false;
    if (leafletMap) { leafletMap.remove(); leafletMap = null; }
    showToast('위치 설정이 해제되었습니다.');
  } catch {
    showToast('위치 해제에 실패했습니다.', 'error');
  }
};

onMounted(fetchData);
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.5s ease-out forwards;
}
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }
</style>
