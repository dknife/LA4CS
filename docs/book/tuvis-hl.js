// tex2html.py 가 code/tuvis.py 에서 생성한다. 직접 고치지 말 것.
(function () {
  if (!window.Prism || !Prism.languages.python) return;
  Prism.languages.insertBefore('python', 'class-name', {
    'tuvis': { pattern: /(^|[^.\w])(?:draw_plane_from_normal|draw_points_in_matrix|draw_bounding_sphere|animate_transform|draw_space_mat22|new_matrix_axes|draw_circle_3d|draw_circle_2d|draw_transform|draw_polygons|tuvis_figure|draw_vectors|tuvis_render|draw_polygon|draw_columns|draw_planes|show_matrix|draw_circle|draw_matrix|draw_vector|draw_points|tuvis_start|new_axes3d|draw_plane|draw_mat33|draw_mat22|draw_vec2d|draw_curve|draw_vec3d|draw_grid|transform|draw_line|draw_aabb|draw_text|new_axes|draw_obb|figure2d|figure3d|set_cam|setCam)(?=\s*\()/, lookbehind: true }
  });
})();
