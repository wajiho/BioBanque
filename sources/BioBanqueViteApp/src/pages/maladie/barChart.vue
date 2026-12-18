<script setup>
import * as echarts from 'echarts/core'
import { BarChart } from 'echarts/charts';
import { TitleComponent, TooltipComponent, GridComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { type_color } from '@/stores/types';

echarts.use([BarChart, TitleComponent, TooltipComponent, CanvasRenderer, GridComponent])

const props = defineProps({
    barData: Array
})

const echartBar = ref(null)

function setData() {
    const y_data = []
    const x_data = []
    props.barData.forEach(element => {
        y_data.push(element.type);
        x_data.push(element.nb_echantillons)
    });

    echartBar.value.setOption({
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        xAxis: {
            type: 'value',
            axisLabel: { formatter: value => new Intl.NumberFormat('fr-FR').format(value) }
        },
        yAxis: {
            type: 'category',
            data: y_data,
            inverse: true // Car sinon echarts met le premier axe en bas
        },
        series: [
            {
                name: 'Échantillons',
                type: 'bar',
                data: x_data,
                itemStyle: {
                    color: (params) => {
                        return type_color[y_data[params.dataIndex]] ?? "black"
                    }
                }
            }
        ]

    })
}

onMounted(() => {
    const bar_chart = document.getElementById('bar-chart')
    echartBar.value = echarts.init(bar_chart)
    setData()
    const resizeObserver = new ResizeObserver(() => {
        if (echartBar.value)
            echartBar.value.resize()
    })

    resizeObserver.observe(bar_chart)
})

// Car les données récupérées de l'api ne sont pas directement disponibles
watch(() => props.barData, (newBarData) => {
    setData()
})

onBeforeUnmount(() => {
    if (echartBar.value) {
        echartBar.value.dispose()
        echartBar.value = null
    }
})
</script>

<template>
    <div id="bar-chart"></div>
</template>

<style scoped>
#bar-chart {
    flex: 1;
}
</style>