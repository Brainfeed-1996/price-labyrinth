import { useState, useRef, useEffect, RefObject } from 'react'

interface MagneticEffectOptions {
  strength?: number
  radius?: number
}

export const useMagneticEffect = <T extends HTMLElement>(
  options: MagneticEffectOptions = {}
): {
  ref: RefObject<T>
  position: { x: number; y: number }
  isActive: boolean
} => {
  const { strength = 20, radius = 100 } = options
  const ref = useRef<T>(null)
  const [position, setPosition] = useState({ x: 0, y: 0 })
  const [isActive, setIsActive] = useState(false)

  useEffect(() => {
    const element = ref.current
    if (!element) return

    const handleMouseMove = (e: MouseEvent) => {
      const rect = element.getBoundingClientRect()
      const centerX = rect.left + rect.width / 2
      const centerY = rect.top + rect.height / 2
      
      const distanceX = e.clientX - centerX
      const distanceY = e.clientY - centerY
      const distance = Math.sqrt(distanceX ** 2 + distanceY ** 2)

      if (distance < radius) {
        setIsActive(true)
        const force = (radius - distance) / radius
        const moveX = (distanceX / distance) * strength * force * force
        const moveY = (distanceY / distance) * strength * force * force
        setPosition({ x: moveX, y: moveY })
      } else {
        setIsActive(false)
        setPosition({ x: 0, y: 0 })
      }
    }

    const handleMouseLeave = () => {
      setIsActive(false)
      setPosition({ x: 0, y: 0 })
    }

    element.addEventListener('mousemove', handleMouseMove)
    element.addEventListener('mouseleave', handleMouseLeave)

    return () => {
      element.removeEventListener('mousemove', handleMouseMove)
      element.removeEventListener('mouseleave', handleMouseLeave)
    }
  }, [strength, radius])

  return { ref, position, isActive }
}