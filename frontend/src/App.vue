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
        <div class="value" style="font-size: 14px;">{{ lastUpdated || '未更新' }}</div>
      </div>
      <div class="stat-card">
        <h3>数据来源</h3>
        <div class="value" style="font-size: 14px;">东方财富</div>
      </div>
    </div>

    <div v-if="error" class="error">
      {{ error }}
    </div>

    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
      <p>正在获取基金数据，可能需要几分钟时间...</p>
    </div>

    <div v-if="!loading && funds.length > 0" class="fund-list">
      <div v-for="fund in funds" :key="fund.code" class="fund-card" @click="showHoldings(fund)">
        <h3>{{ fund.name }}</h3>
        <p>基金代码: {{ fund.code }}</p>
        <p>持仓数量: {{ fund.holdings ? fund.holdings.length : 0 }} 只股票</p>
      </div>
    </div>

    <div v-if="!loading && funds.length === 0 && !error" class="loading">
      <p>暂无数据，请点击"刷新数据"按钮获取基金信息</p>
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
                <th>持股数(万股)</th>
                <th>持仓市值(万元)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(holding, index) in selectedFund.holdings" :key="index" :class="{ highlight: isHynixHolding(holding) }">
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

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const funds = ref([])
const loading = ref(false)
const error = ref('')
const lastUpdated = ref('')
const selectedFund = ref(null)

const loadFunds = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await axios.get('/api/funds')
    
    if (response.data.success) {
      funds.value = response.data.data
      lastUpdated.value = new Date().toLocaleString('zh-CN')
    } else {
      error.value = response.data.error || '获取数据失败'
    }
  } catch (err) {
    error.value = '网络错误: ' + (err.message || '未知错误')
  } finally {
    loading.value = false
  }
}

const showHoldings = (fund) => {
  selectedFund.value = fund
}

const isHynixHolding = (holding) => {
  const name = holding['股票名称'] || ''
  return name.includes('海力士') || name.toLowerCase().includes('hynix')
}
</script>
