<template>
  <div class="container">
    <div class="header">
      <h1>海力士相关基金查询系统</h1>
      <p>基于 akshare 获取包含海力士持仓的国内基金信息</p>
    </div>

    <button class="refresh-btn" @click="loadFunds" :disabled="loading">
      {{ loading ? '加载中...' : '刷新数据' }}
    </button>

    <div class="stats">
      <div class="stat-card">
        <h3>查询到的基金数量</h3>
        <div class="value">{{ funds.length }}</div>
      </div>
      <div class="stat-card">
        <h3>上次更新时间</h3>
        <div class="value">{{ lastUpdated }}</div>
      </div>
      <div class="stat-card">
        <h3>数据来源</h3>
        <div class="value">{{ dataSourceDisplay }}</div>
      </div>
    </div>

    <div v-if="dataSource === 'mock'" class="info-notice">
      提示：当前显示的是示例数据。由于 akshare 访问东方财富可能被反爬虫限制，且大多数国内基金可能不直接持有海力士股票。你可以尝试点击刷新数据获取实时数据。
    </div>

    <div v-if="error" class="error">
      {{ error }}
    </div>

    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
      <p>正在获取基金数据，可能需要几分钟时间...</p>
    </div>

    <div v-if="!loading && funds.length > 0" class="fund-list">
      <div
        v-for="fund in funds"
        :key="fund.code"
        class="fund-card"
        @click="showHoldings(fund)"
      >
        <h3>{{ fund.name }}</h3>
        <p>基金代码: {{ fund.code }}</p>
        <p>持仓数量: {{ fund.holdings.length }} 只股票</p>
      </div>
    </div>

    <div v-if="!loading && funds.length === 0 && !error" class="loading">
      <p>暂无数据，请点击刷新数据按钮获取基金信息</p>
    </div>

    <div v-if="selectedFund" class="holdings-modal" @click.self="selectedFund = null">
      <div class="modal-content">
        <div class="modal-header">
          <h2>{{ selectedFund.name }} ({{ selectedFund.code }})</h2>
          <button class="close-btn" @click="selectedFund = null">&times;</button>
        </div>
        <div class="modal-body">
          <table class="holdings-table">
            <thead>
              <tr>
                <th>序号</th>
                <th>股票代码</th>
                <th>股票名称</th>
                <th>占净值比例</th>
                <th>持股数</th>
                <th>持仓市值</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(holding, index) in selectedFund.holdings"
                :key="index"
                :class="{ highlight: isHynixHolding(holding) }"
              >
                <td>{{ index + 1 }}</td>
                <td>{{ holding['股票代码'] }}</td>
                <td>{{ holding['股票名称'] }}</td>
                <td>{{ holding['占净值比例'] }}</td>
                <td>{{ holding['持股数(万股)'] }}</td>
                <td>{{ holding['持仓市值(万元)'] }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, defineComponent } from 'vue'

export default defineComponent({
  name: 'App',
  setup() {
    const funds = ref([])
    const loading = ref(false)
    const error = ref('')
    const lastUpdated = ref('未更新')
    const selectedFund = ref(null)
    const dataSource = ref('')

    const API_URL = 'http://127.0.0.1:5000'

    const dataSourceDisplay = computed(() => {
      if (dataSource.value === 'mock') {
        return '示例数据'
      } else if (dataSource.value === 'akshare') {
        return '东方财富(实时)'
      }
      return '--'
    })

    const loadFunds = async () => {
      loading.value = true
      error.value = ''

      try {
        console.log('开始请求 API:', API_URL + '/api/funds')
        
        const controller = new AbortController()
        const timeoutId = setTimeout(() => controller.abort(), 120000)
        
        const response = await fetch(API_URL + '/api/funds', {
          method: 'GET',
          signal: controller.signal,
          headers: {
            'Accept': 'application/json'
          }
        })
        
        clearTimeout(timeoutId)
        
        console.log('API 响应状态:', response.status)
        
        if (!response.ok) {
          throw new Error('HTTP 错误: ' + response.status)
        }
        
        const data = await response.json()
        console.log('API 返回数据:', data)
        
        if (data.success) {
          funds.value = data.data
          dataSource.value = data.source || ''
          lastUpdated.value = new Date().toLocaleString('zh-CN')
        } else {
          error.value = data.error || '获取数据失败'
        }
      } catch (err) {
        console.error('请求失败:', err)
        
        if (err.name === 'AbortError') {
          error.value = '请求超时，请稍后重试'
        } else if (err.message) {
          error.value = '网络错误: ' + err.message
        } else {
          error.value = '网络错误: 未知错误'
        }
      } finally {
        loading.value = false
      }
    }

    const showHoldings = (fund) => {
      selectedFund.value = fund
    }

    const isHynixHolding = (holding) => {
      const name = holding['股票名称'] || ''
      const nameLower = name.toLowerCase()
      return name.includes('海力士') ||
             nameLower.includes('hynix') ||
             nameLower.includes('sk hynix')
    }

    return {
      funds,
      loading,
      error,
      lastUpdated,
      selectedFund,
      dataSource,
      dataSourceDisplay,
      loadFunds,
      showHoldings,
      isHynixHolding
    }
  }
})
</script>
