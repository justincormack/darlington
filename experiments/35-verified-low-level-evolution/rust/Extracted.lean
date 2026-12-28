import RustOps

open Pilot Rust35

namespace Rust35.Base

def add35 (v1 : Frame) : Quad :=
  let v5 := v1.x 0
  let v6 := v1.y 0
  let v4 := overflow v5 v6
  let v2 := v4.1
  let v3 := v4.2
  let v10 := v1.x 1
  let v11 := v1.y 1
  let v9 := overflow v10 v11
  let v7 := v9.1
  let v8 := v9.2
  let v15 := cast64 v3
  let v14 := overflow v7 v15
  let v12 := v14.1
  let v13 := v14.2
  let v19 := v1.x 2
  let v20 := v1.y 2
  let v18 := overflow v19 v20
  let v16 := v18.1
  let v17 := v18.2
  let v25 := Bool.or v8 v13
  let v24 := cast64 v25
  let v23 := overflow v16 v24
  let v21 := v23.1
  let v22 := v23.2
  let v27 := Bool.or v17 v22
  let v26 := cast64 v27
  let v0 := quad v2 v12 v21 v26
  v0

def len35 (v1 : Quad) : Word :=
  let v2 := v1 3
  if v2.val ≠ 0 then
    let v0 := (4 : Word)
    v0
  else
    let v3 := v1 2
    if v3.val ≠ 0 then
      let v0 := (3 : Word)
      v0
    else
      let v4 := v1 1
      if v4.val ≠ 0 then
        let v0 := (2 : Word)
        v0
      else
        let v6 := v1 0
        let v5 := ne64 v6 (0 : Word)
        let v0 := cast64 v5
        v0

def sum35 (v1 : Frame) : Word × Writes :=
  let v3 := v1.a
  let v2 := gt64 v3 (3 : Word)
  if v2 = true then
    let v0 := (255 : Word)
    (v0, [])
  else
    let v5 := v1.b
    let v4 := gt64 v5 (3 : Word)
    if v4 = true then
      let v0 := (255 : Word)
      (v0, [])
    else
      let v7 := v1.cap
      let v6 := gt64 v7 (4 : Word)
      if v6 = true then
        let v0 := (255 : Word)
        (v0, [])
      else
        let v9 := v1
        let v8 := add35 v9
        let v10 := v8
        let v0 := len35 v10
        let v12 := v1.cap
        let v11 := gt64 v0 v12
        if v11 = true then
          let v0 := (254 : Word)
          (v0, [])
        else
          let v13 := gt64 v0 (0 : Word)
          if v13 = true then
            let v14 := v8 0
            let store0 : Fin 4 × Word := (0, v14)
            let v15 := gt64 v0 (1 : Word)
            if v15 = true then
              let v16 := v8 1
              let store1 : Fin 4 × Word := (1, v16)
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store2 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store3 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2, store3])
                else
                  (v0, [store0, store1, store2])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
            else
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store1 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
          else
            let v15 := gt64 v0 (1 : Word)
            if v15 = true then
              let v16 := v8 1
              let store0 : Fin 4 × Word := (1, v16)
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store1 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
            else
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store0 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store0 : Fin 4 × Word := (3, v20)
                  (v0, [store0])
                else
                  (v0, [])

end Rust35.Base
namespace Rust35.Edited

def add35 (v1 : Frame) : Quad :=
  let v5 := v1.x 0
  let v6 := v1.y 0
  let v4 := overflow v5 v6
  let v2 := v4.1
  let v3 := v4.2
  let v10 := v1.x 1
  let v11 := v1.y 1
  let v9 := overflow v10 v11
  let v7 := v9.1
  let v8 := v9.2
  let v15 := cast64 v3
  let v14 := overflow v7 v15
  let v12 := v14.1
  let v13 := v14.2
  let v19 := v1.x 2
  let v20 := v1.y 2
  let v18 := overflow v19 v20
  let v16 := v18.1
  let v17 := v18.2
  let v25 := Bool.or v8 v13
  let v24 := cast64 v25
  let v23 := overflow v16 v24
  let v21 := v23.1
  let v22 := v23.2
  let v27 := Bool.or v17 v22
  let v26 := cast64 v27
  let v0 := quad v2 v12 v21 v26
  v0

def len35 (v1 : Quad) : Word :=
  let v2 := v1 3
  let v4 := v1 2
  let v3 := or64 v2 v4
  let v6 := v1 1
  let v5 := or64 v3 v6
  let v8 := v1 0
  let v7 := or64 v5 v8
  let v12 := ne64 v2 (0 : Word)
  let v11 := cast64 v12
  let v14 := ne64 v3 (0 : Word)
  let v13 := cast64 v14
  let v10 := HAdd.hAdd v11 v13
  let v16 := ne64 v5 (0 : Word)
  let v15 := cast64 v16
  let v9 := HAdd.hAdd v10 v15
  let v18 := ne64 v7 (0 : Word)
  let v17 := cast64 v18
  let v0 := HAdd.hAdd v9 v17
  v0

def sum35 (v1 : Frame) : Word × Writes :=
  let v3 := v1.a
  let v2 := gt64 v3 (3 : Word)
  if v2 = true then
    let v0 := (255 : Word)
    (v0, [])
  else
    let v5 := v1.b
    let v4 := gt64 v5 (3 : Word)
    if v4 = true then
      let v0 := (255 : Word)
      (v0, [])
    else
      let v7 := v1.cap
      let v6 := gt64 v7 (4 : Word)
      if v6 = true then
        let v0 := (255 : Word)
        (v0, [])
      else
        let v9 := v1
        let v8 := add35 v9
        let v10 := v8
        let v0 := len35 v10
        let v12 := v1.cap
        let v11 := gt64 v0 v12
        if v11 = true then
          let v0 := (254 : Word)
          (v0, [])
        else
          let v13 := gt64 v0 (0 : Word)
          if v13 = true then
            let v14 := v8 0
            let store0 : Fin 4 × Word := (0, v14)
            let v15 := gt64 v0 (1 : Word)
            if v15 = true then
              let v16 := v8 1
              let store1 : Fin 4 × Word := (1, v16)
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store2 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store3 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2, store3])
                else
                  (v0, [store0, store1, store2])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
            else
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store1 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
          else
            let v15 := gt64 v0 (1 : Word)
            if v15 = true then
              let v16 := v8 1
              let store0 : Fin 4 × Word := (1, v16)
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store1 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store2 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1, store2])
                else
                  (v0, [store0, store1])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
            else
              let v17 := gt64 v0 (2 : Word)
              if v17 = true then
                let v18 := v8 2
                let store0 : Fin 4 × Word := (2, v18)
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store1 : Fin 4 × Word := (3, v20)
                  (v0, [store0, store1])
                else
                  (v0, [store0])
              else
                let v19 := gt64 v0 (3 : Word)
                if v19 = true then
                  let v20 := v8 3
                  let store0 : Fin 4 × Word := (3, v20)
                  (v0, [store0])
                else
                  (v0, [])

end Rust35.Edited
