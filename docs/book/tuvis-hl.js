// tex2html.py 가 code/tuvis.py 에서 생성한다. 직접 고치지 말 것.
(function () {
  if (!window.Prism || !Prism.languages.python) return;
  Prism.languages.insertBefore('python', 'class-name', {
    'tuvis': { pattern: /(^|[^.\w])(?:draw_plane_from_normal|draw_points_in_matrix|draw_bounding_sphere|animate_transform|draw_space_mat22|new_matrix_axes|draw_circle_2d|draw_circle_3d|draw_transform|draw_polygons|tuvis_figure|tuvis_render|draw_polygon|draw_columns|draw_vectors|tuvis_start|draw_matrix|draw_points|draw_circle|show_matrix|draw_vector|draw_planes|draw_vec3d|draw_mat22|new_axes3d|draw_plane|draw_curve|draw_vec2d|draw_mat33|transform|draw_line|draw_grid|draw_aabb|draw_text|draw_obb|figure3d|new_axes|figure2d|set_cam|setCam)(?=\s*\()/, lookbehind: true }
  });
})();
