# CSS Positioning and Styling Notes

A quick reference for the changes I learned to make to my personal
website.

## 1. Move the expertise box left, right, up, or down

The list on the right side of the hero section is controlled by the
`.expertise` class in `styles.css`.

Add this rule at the bottom of `styles.css`:

``` css
@media (min-width: 761px) {
    .expertise {
        transform: translate(-40px, -20px);
    }
}
```

The two values control movement:

-   First value: horizontal movement (X).
    -   Negative = left
    -   Positive = right
-   Second value: vertical movement (Y).
    -   Negative = up
    -   Positive = down

Examples:

``` css
transform: translate(-60px, 0);  /* 60px left */
transform: translate(40px, 0);   /* 40px right */
transform: translate(0, -40px);  /* 40px up */
transform: translate(0, 40px);   /* 40px down */
transform: translate(-60px, 30px); /* 60px left and 30px down */
```

The media query applies the movement only on desktop, leaving the mobile
layout unchanged.

## 2. Make the pink arrow bigger

The pink triangle beside the active expertise item is controlled by
`.focus-marker`.

Its size is made with CSS borders. Increase the border widths to make it
bigger:

``` css
.focus-marker {
    border-top: 10px solid transparent;
    border-bottom: 10px solid transparent;
    border-left: 17px solid var(--pink);
}
```

The `border-left` value controls the arrow's length, while the top and
bottom borders control its height.

The mobile stylesheet has its own arrow-size settings. Adjust those
separately if you also want a larger arrow on mobile:

``` css
@media (max-width: 760px) {
    .focus-marker {
        border-top-width: 7px;
        border-bottom-width: 7px;
        border-left-width: 12px;
    }
}
```

## 3. Make the hero background more blurry

The background image is controlled by `.hero-backdrop`.

The original CSS used:

``` css
filter: blur(3px);
transform: scale(1.03);
```

To make it softer, increase the blur and slightly increase the scale:

``` css
.hero-backdrop {
    filter: blur(7px);
    transform: scale(1.05);
}
```

Approximate blur guide:

  Blur value   Effect
  ------------ ---------------------
  `3px`        Slight blur
  `5px`        Soft blur
  `7px`        More cinematic blur
  `10px`       Strong blur
  `14px`       Very blurry

The scale helps prevent blurred edges from becoming visible around the
image.

## 4. Useful CSS concepts

-   **Class selector:** `.expertise` selects elements with the
    `expertise` class.
-   **`transform: translate(x, y)`:** Moves an element horizontally and
    vertically without changing the normal document layout.
-   **`filter: blur(npx)`:** Applies blur to an element, such as a
    background image.
-   **`border`:** Can create simple shapes, including CSS triangles.
-   **Media query:** `@media (min-width: 761px)` or
    `@media (max-width: 760px)` applies styles only at specified screen
    widths.
-   **CSS variables:** `var(--pink)` reuses the pink color defined
    elsewhere in the stylesheet.

## 5. Editing safely

1.  Open `styles.css`.
2.  Find the relevant selector (`.expertise`, `.focus-marker`, or
    `.hero-backdrop`).
3.  Change only the values you want to adjust.
4.  Save the file and refresh the website.
5.  If the old styling remains visible, do a hard refresh
    (`Ctrl + Shift + R`).
6.  Test both desktop and mobile widths.

**Tip:** Change one value at a time. This makes it easier to see what
each adjustment does and undo it if needed.
