<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

interface GalleryImage {
  src: string
  alt: string
}

const visible = ref(false)
const images = ref<GalleryImage[]>([])
const currentIndex = ref(0)
const scale = ref(1)
const offsetX = ref(0)
const offsetY = ref(0)
const dragging = ref(false)
let dragStartX = 0
let dragStartY = 0
let startOffsetX = 0
let startOffsetY = 0

const current = computed(() => images.value[currentIndex.value] ?? null)
const hasMultiple = computed(() => images.value.length > 1)

function resetTransform() {
  scale.value = 1
  offsetX.value = 0
  offsetY.value = 0
}

function openForImage(imgEl: HTMLImageElement) {
  const allImgs = Array.from(
    document.querySelectorAll<HTMLImageElement>('.vp-doc img:not(.no-zoom)')
  )
  const list = allImgs.map((el) => ({
    src: el.currentSrc || el.src,
    alt: el.alt || ''
  }))
  const idx = allImgs.indexOf(imgEl)
  images.value = list.length ? list : [{ src: imgEl.currentSrc || imgEl.src, alt: imgEl.alt || '' }]
  currentIndex.value = idx >= 0 ? idx : 0
  resetTransform()
  visible.value = true
  document.documentElement.style.overflow = 'hidden'
}

function close() {
  visible.value = false
  dragging.value = false
  document.documentElement.style.overflow = ''
}

function prev() {
  if (!hasMultiple.value) return
  currentIndex.value = (currentIndex.value - 1 + images.value.length) % images.value.length
  resetTransform()
}

function next() {
  if (!hasMultiple.value) return
  currentIndex.value = (currentIndex.value + 1) % images.value.length
  resetTransform()
}

function zoomBy(delta: number) {
  const nextScale = Math.min(3.5, Math.max(0.5, Number((scale.value + delta).toFixed(2))))
  scale.value = nextScale
  if (nextScale <= 1) {
    offsetX.value = 0
    offsetY.value = 0
  }
}

function onWheel(e: WheelEvent) {
  e.preventDefault()
  zoomBy(e.deltaY < 0 ? 0.2 : -0.2)
}

function onPointerDown(e: PointerEvent) {
  if (scale.value <= 1) return
  dragging.value = true
  dragStartX = e.clientX
  dragStartY = e.clientY
  startOffsetX = offsetX.value
  startOffsetY = offsetY.value
  ;(e.currentTarget as HTMLElement).setPointerCapture(e.pointerId)
}

function onPointerMove(e: PointerEvent) {
  if (!dragging.value) return
  offsetX.value = startOffsetX + (e.clientX - dragStartX)
  offsetY.value = startOffsetY + (e.clientY - dragStartY)
}

function onPointerUp() {
  dragging.value = false
}

function onDoubleClick() {
  if (scale.value > 1) {
    resetTransform()
  } else {
    scale.value = 2
  }
}

function onDocumentClick(e: MouseEvent) {
  const target = e.target as HTMLElement | null
  if (!target || target.tagName !== 'IMG') return
  const img = target as HTMLImageElement
  if (!img.closest('.vp-doc') || img.classList.contains('no-zoom')) return
  if (img.closest('a')) return
  openForImage(img)
}

function onKeyDown(e: KeyboardEvent) {
  if (!visible.value) return
  if (e.key === 'Escape') close()
  else if (e.key === 'ArrowLeft') prev()
  else if (e.key === 'ArrowRight') next()
  else if (e.key === '+' || e.key === '=') zoomBy(0.25)
  else if (e.key === '-') zoomBy(-0.25)
  else if (e.key === '0') resetTransform()
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
  window.addEventListener('keydown', onKeyDown)
})

onUnmounted(() => {
  document.removeEventListener('click', onDocumentClick)
  window.removeEventListener('keydown', onKeyDown)
  document.documentElement.style.overflow = ''
})
</script>

<template>
  <Teleport to="body">
    <Transition name="lc-lb-fade">
      <div
        v-if="visible && current"
        class="lc-lightbox"
        role="dialog"
        aria-modal="true"
        @click.self="close"
        @wheel="onWheel"
      >
        <div class="lc-lb-toolbar">
          <div class="lc-lb-caption">
            <span v-if="hasMultiple" class="lc-lb-counter">
              {{ currentIndex + 1 }} / {{ images.length }}
            </span>
            <span class="lc-lb-alt">{{ current.alt || '图片预览' }}</span>
          </div>

          <div class="lc-lb-actions">
            <button type="button" class="lc-lb-btn" title="缩小 (-)" @click="zoomBy(-0.25)">−</button>
            <button type="button" class="lc-lb-btn lc-lb-scale" title="重置缩放 (0)" @click="resetTransform">
              {{ Math.round(scale * 100) }}%
            </button>
            <button type="button" class="lc-lb-btn" title="放大 (+)" @click="zoomBy(0.25)">+</button>
            <button type="button" class="lc-lb-btn lc-lb-close" title="关闭 (ESC)" @click="close">✕</button>
          </div>
        </div>

        <button
          v-if="hasMultiple"
          type="button"
          class="lc-lb-nav lc-lb-prev"
          title="上一张 (←)"
          @click.stop="prev"
        >
          ‹
        </button>

        <div class="lc-lb-stage" @click.self="close">
          <img
            :src="current.src"
            :alt="current.alt"
            class="lc-lb-img"
            :class="{ 'is-zoomed': scale > 1, 'is-dragging': dragging }"
            :style="{
              transform: `translate3d(${offsetX}px, ${offsetY}px, 0) scale(${scale})`
            }"
            draggable="false"
            @dblclick.stop="onDoubleClick"
            @pointerdown="onPointerDown"
            @pointermove="onPointerMove"
            @pointerup="onPointerUp"
            @pointercancel="onPointerUp"
          />
        </div>

        <button
          v-if="hasMultiple"
          type="button"
          class="lc-lb-nav lc-lb-next"
          title="下一张 (→)"
          @click.stop="next"
        >
          ›
        </button>

        <div class="lc-lb-hint">
          滚轮或双击缩放 · 放大后可拖拽 · ← / → 切换 · ESC 关闭
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.lc-lightbox {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: rgba(10, 14, 22, 0.88);
  backdrop-filter: blur(6px);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  user-select: none;
}

.lc-lb-toolbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 20px;
  background: linear-gradient(to bottom, rgba(10, 14, 22, 0.85), rgba(10, 14, 22, 0));
  color: #f8fafc;
}

.lc-lb-caption {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  font-size: 14px;
}

.lc-lb-counter {
  flex-shrink: 0;
  padding: 2px 9px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  font-weight: 600;
}

.lc-lb-alt {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: rgba(248, 250, 252, 0.9);
}

.lc-lb-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.lc-lb-btn {
  height: 32px;
  min-width: 32px;
  padding: 0 10px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.08);
  color: #f8fafc;
  font-size: 15px;
  cursor: pointer;
  transition: background 0.15s ease;
}

.lc-lb-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.lc-lb-scale {
  font-size: 12px;
  font-weight: 600;
  min-width: 54px;
}

.lc-lb-close {
  margin-left: 6px;
  font-size: 14px;
}

.lc-lb-stage {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 56px 64px 44px;
  overflow: hidden;
}

.lc-lb-img {
  max-width: 92vw;
  max-height: 84vh;
  object-fit: contain;
  border-radius: 10px;
  background: #ffffff;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.55);
  transition: transform 0.14s ease-out;
  cursor: zoom-in;
  touch-action: none;
}

.lc-lb-img.is-zoomed {
  cursor: grab;
}

.lc-lb-img.is-dragging {
  cursor: grabbing;
  transition: none;
}

.lc-lb-nav {
  position: fixed;
  top: 50%;
  transform: translateY(-50%);
  z-index: 2;
  width: 44px;
  height: 44px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(15, 23, 42, 0.65);
  color: #f8fafc;
  font-size: 28px;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.15s ease, transform 0.15s ease;
}

.lc-lb-nav:hover {
  background: rgba(255, 255, 255, 0.22);
}

.lc-lb-prev {
  left: 16px;
}

.lc-lb-next {
  right: 16px;
}

.lc-lb-hint {
  position: fixed;
  bottom: 12px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: rgba(248, 250, 252, 0.65);
  pointer-events: none;
  white-space: nowrap;
}

.lc-lb-fade-enter-active,
.lc-lb-fade-leave-active {
  transition: opacity 0.18s ease;
}

.lc-lb-fade-enter-from,
.lc-lb-fade-leave-to {
  opacity: 0;
}

@media (max-width: 640px) {
  .lc-lb-stage {
    padding: 56px 12px 40px;
  }

  .lc-lb-nav {
    width: 36px;
    height: 36px;
    font-size: 22px;
  }

  .lc-lb-hint {
    display: none;
  }
}
</style>
