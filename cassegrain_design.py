import numpy as np

class CassegrainDesigner:
    def __init__(self, frequency_hz, main_diameter_m, f_d_ratio, sub_diameter_ratio=0.1):
        """
        Initialize Cassegrain Antenna Designer.
        
        Args:
            frequency_hz: Operating frequency in Hz
            main_diameter_m: Diameter of main reflector (Dm)
            f_d_ratio: Focal length to Diameter ratio (Fm/Dm) of main reflector
            sub_diameter_ratio: Ratio of sub-reflector diameter to main diameter (Ds/Dm)
        """
        self.c = 299792458  # Speed of light
        self.freq = frequency_hz
        self.wavelength = self.c / self.freq
        
        self.Dm = main_diameter_m
        self.Fm = main_diameter_m * f_d_ratio
        self.Ds = main_diameter_m * sub_diameter_ratio
        
        # Calculate derived parameters
        self._calculate_geometry()
        
    def _calculate_geometry(self):
        """
        Calculate geometric parameters of the Cassegrain system.
        """
        # 1. Main Reflector (Paraboloid)
        # Equation: x^2 + y^2 = 4 * Fm * z (vertex at origin)
        self.depth_main = self.Dm**2 / (16 * self.Fm)
        
        # 2. Sub Reflector (Hyperboloid)
        # We need to determine position of sub-reflector and feed.
        # Standard configuration: Feed is located at the vertex of the main reflector (or slightly in front/behind).
        # Let's assume Feed is exactly at the vertex of the main reflector (z=0) for simplicity of this calculator,
        # or we define a 'feed_position' parameter. 
        # Actually, in Cassegrain, the main focus F1 coincides with the virtual focus of the hyperbola.
        # The other focus of the hyperbola F2 is where the feed phase center is placed.
        
        # Let's place Main Reflector vertex at z=0.
        # Main Focus F1 is at z = Fm.
        # Feed Phase Center F2 is typically near z=0. Let's assume F2 is at z=0 (at the vertex).
        
        self.F1_z = self.Fm  # Virtual focus of hyperbola
        self.F2_z = 0.0      # Real focus of hyperbola (Feed position)
        
        # Hyperbola parameters:
        # Distance between foci (2c) = Fm - 0 = Fm
        # c_hyp = Fm / 2
        
        c_hyp = (self.F1_z - self.F2_z) / 2
        self.hyperbola_center_z = (self.F1_z + self.F2_z) / 2 # Center of hyperbola
        
        # To find 'a' (vertex distance from center) for hyperbola:
        # We need to satisfy the sub-reflector diameter constraint.
        # The sub-reflector is a section of the hyperbola.
        # The ray from the edge of the main dish (at Dm/2) goes to F1.
        # The sub-reflector must intercept this ray and reflect it to F2.
        
        # Angle of edge ray from F1 (Focus of Parabola)
        # theta_m: Angle subtended by main dish edge at focus
        # tan(theta_m_half) = (Dm/2) / (Fm - depth_main)  <-- No, focus is at Fm. Vertex at 0.
        # Ray from (Dm/2, depth_main) to (0, Fm).
        # Slope = (Fm - depth_main) / (0 - Dm/2) ... wait.
        
        # Using geometry formulas for Cassegrain:
        # Magnification M = e + 1 / (e - 1) where e is eccentricity.
        # Equivalent Focal Length Fe = M * Fm
        
        # We need to determine 'e' (eccentricity) or 'a'.
        # We have the Sub-reflector diameter Ds.
        # The sub-reflector is located between F1 and F2.
        # Its geometric vertex is at (center_z - a) (facing F2) ?? No, hyperbolic branches.
        # The active surface is the one convex to F1? No, concave to F1?
        # Cassegrain sub-reflector is convex hyperboloid.
        # It reflects rays converging to F1 (behind it) back to F2 (in front of it).
        
        # Let's use the explicit Magnification formula derived from sub-reflector diameter/position.
        # Typically we position the sub-reflector to block a certain angle or based on feed illumination.
        # Let's assume the Sub-reflector is placed such that it captures the rays from the edge of the main dish.
        
        # Simple Geometry:
        # Tan(theta_v) = (Dm/2) / (Fm - depth_main) # Angle of ray from virtual focus? No.
        
        # Let's use the blockage condition. 
        # For a specified sub-reflector diameter Ds, the sub-reflector is placed at distance Ls from F1.
        # Dm/Fm ~ Ds/Ls (approximation for small angles).
        # Ls = F1_z - z_sub_vertex
        
        # Let's calculate Magnification M based on Ds.
        # Angle subtended by main dish at focus: 2 * atan( (Dm/2) / (Fm - depth_main) ) ?
        # Actually standard formula: phi_e = 2 * atan( 1 / (4 * F_d_ratio) )  (half-angle)
        
        phi_e = 2 * np.arctan(1 / (4 * (self.Fm / self.Dm)))
        
        # The sub-reflector must subtend the same angle phi_e from F1 (virtual focus) 
        # to intercept the marginal rays.
        # Its distance from F1, let's call it L_v (distance from virtual focus to subreflector).
        # Ds / 2 = L_v * tan(phi_e/2)
        
        L_v = (self.Ds / 2) / np.tan(phi_e / 2)
        
        # L_v is the distance from F1 to the sub-reflector intersection point?
        # Actually it's complex because the subreflector is curved.
        # But usually we define the vertex position.
        
        # Let's stick to the classic parameters:
        # fc: distance between foci = Fm (if feed at vertex)
        # M = magnification.
        # We can determine M if we know the feed beamwidth, OR we determine M from geometry defined by Ds.
        
        # Define:
        # Lr = distance from feed (F2) to sub-reflector vertex.
        # Lv = distance from virtual focus (F1) to sub-reflector vertex.
        # Sub-reflector eccentricity e = (Lr + Lv) / (Lr - Lv)
        # Magnification M = (e + 1) / (e - 1) = Lr / Lv
        
        # F1 is at z = Fm. F2 is at z = 0. Distance foci = Fm.
        # Vertex of sub-reflector V_s is at z = z_sub.
        # Lv = Fm - z_sub
        # Lr = z_sub - 0 = z_sub
        # So Fm = Lv + Lr
        
        # Also constraint: We want the diameter at the edge of illumination to be Ds.
        # This relates M and the blockage ratio.
        # Blockage ratio B = Ds / Dm
        # Approx: B = Lv / Fm ? No.
        
        # Let's calculate 'z_sub' (position of subreflector vertex) to satisfy Ds.
        # Ray geometry at edge:
        # Ray from Dm edge goes towards F1.
        # Eq of ray: passes through (Dm/2, depth_main) and (0, Fm).
        # Slope m = (Fm - depth_main) / (0 - Dm/2)
        # Eq: r - 0 = (1/m) * (z - Fm)  (using r, z coords)
        # r = (z - Fm) * (Dm/2) / (depth_main - Fm)
        # At z = z_sub? No, the sub-reflector edge is NOT at the vertex.
        
        # Simplified Design logic from "Antenna Theory" (Balanis) or similar:
        # Given Dm, Fm, and M (Magnification).
        # We usually pick M to match the Feed illumination angle.
        # OR we pick Ds to minimize blockage.
        
        # Let's calculate M from Ds using the blocking condition is hard analytically without iterations.
        # Let's assume the user wants a standard design.
        # Let's fix the Feed Illumination angle to something reasonable (e.g. +/- 10 degrees) or fix M.
        # Or calculate M based on the sub_diameter_ratio.
        
        # Sub-reflector edges must match the cone from F1 defined by Main dish.
        # Cone half-angle alpha = atan( (Dm/2) / (Fm - depth_main) )
        # Wait, if we use the focus F1, the angle is from the focus.
        # Angle from focus: tan(theta) = y / (Fm - z) ? 
        # For parabola, focal coordinates are (0,0) if vertex at (-Fm).
        # If vertex at (0,0), focus at (0, Fm).
        # Point on parabola (r, z) -> r^2 = 4*Fm*z.
        # z = r^2 / 4Fm
        # Vector from Focus(0, Fm) to (r, z): (r, z-Fm).
        # z - Fm = r^2/4Fm - Fm = (r^2 - 4Fm^2)/4Fm
        # tan(psi) = r / (Fm - z) = r / (Fm - r^2/4Fm)
        # At r = Dm/2:
        # tan(psi_0) = (Dm/2) / (Fm - Dm^2/(16Fm))
        
        r_edge = self.Dm / 2
        z_edge = self.depth_main
        psi_0 = np.arctan2(r_edge, self.Fm - z_edge) # Angle of edge from virtual focus
        
        # Now we place subreflector to intercept this cone.
        # The subreflector diameter Ds is the diameter at the intersection.
        # Note: The intersection is effectively at distance Lv_eff from F1.
        # Ds/2 = Lv_approx * tan(psi_0)
        # So Lv_approx = (Ds/2) / tan(psi_0)
        
        # Let's use this to approximate the subreflector vertex position.
        # The subreflector is hyperbolic, so it's not a flat plate, but Lv refers to the vertex?
        # No, Lv refers to the distance to the point of reflection. 
        # But for design, we can compute the vertex parameters.
        
        # Let's assume we want to fix the subreflector DIAMETER Ds.
        # We need to find the Hyperboloid parameters (a, c) such that the ray at angle psi_0 hits the hyperboloid at radius Ds/2.
        
        # Hyperbola foci at 0 and Fm (Distance 2c_h = Fm). Center at Fm/2.
        # Param c_h = Fm/2.
        # Equation in (r, z') where z' is from center:
        # z'^2/a^2 - r^2/b^2 = 1.   (b^2 = c_h^2 - a^2)
        # We need to find 'a'.
        # Ray from F1 (z=Fm => z' = Fm/2).
        # Ray Angle psi_0. Line equation: r = -tan(psi_0) * (z' - Fm/2).
        # Intersection point must have r = Ds/2.
        # Find z'_int derived from line: Ds/2 = -tan(psi_0) * (z'_int - Fm/2)
        # z'_int = Fm/2 - (Ds/2)/tan(psi_0)
        
        # Now we require point (Ds/2, z'_int) to be on the hyperbola.
        # (z'_int)^2 / a^2 - (Ds/2)^2 / (c_h^2 - a^2) = 1.
        # This is an equation for 'a'.
        # Solve for 'a'.
        
        c_h = self.Fm / 2
        r_int = self.Ds / 2
        z_int_prime = c_h - r_int / np.tan(psi_0)
        
        # a must be in (0, c_h).
        # Solvable numerically or analytically.
        # Let's iterate or assume 'a'.
        # Let's solve for a^2 using standard quadratic formula if possible, or just binary search.
        
        # z^2/A - r^2/(C-A) = 1  (Let A=a^2, C=c_h^2)
        # z^2(C-A) - r^2 A = A(C-A)
        # z^2*C - z^2*A - r^2*A = A*C - A^2
        # A^2 + (-z^2 - r^2 - C) * A + z^2*C = 0
        # Quadratic eq for A.
        
        C_val = c_h**2
        z_sq = z_int_prime**2
        r_sq = r_int**2
        
        coeff_a2 = 1
        coeff_a1 = -(z_sq + r_sq + C_val)
        coeff_a0 = z_sq * C_val
        
        roots = np.roots([coeff_a2, coeff_a1, coeff_a0])
        # We need 0 < A < C.
        valid_A = [x for x in roots if 0 < x < C_val]
        
        if not valid_A:
            # Fallback
            a_hyp = c_h / 2
        else:
            a_hyp = np.sqrt(valid_A[0]) # Usually the smaller root? 
            # Subreflector is usually closer to F1, so 'a' should be such that vertex is correct.
            # Vertices at +/- a relative to center.
            # Distance F1 to Vertex = c_h - a.
            # If A is large, a is close to c_h, vertex close to focus.
            # Check which root makes sense. 
            # Usually unique physical solution.
            
            # Let's take the one that gives reasonable magnification.
            pass
            a_hyp = np.sqrt(min(valid_A))
            
        self.a_hyp = a_hyp
        self.c_hyp = c_h
        self.b_hyp = np.sqrt(c_h**2 - a_hyp**2)
        self.eccentricity = c_h / a_hyp
        self.Magnification = (self.eccentricity + 1) / (self.eccentricity - 1)
        self.Fe = self.Magnification * self.Fm
        
        # Gain calculation (approximate)
        # G = eta * (pi * D / lambda)^2
        # eta ~ 0.55 to 0.7 for Cassegrain
        eta = 0.65
        self.Gain_linear = eta * (np.pi * self.Dm / self.wavelength)**2
        self.Gain_dBi = 10 * np.log10(self.Gain_linear)
        
        self.sub_vertex_z = self.hyperbola_center_z + self.a_hyp # Vertex facing F2??
        # Center is at Fm/2. F1 at Fm, F2 at 0.
        # Hyperbola vertices at Center +/- a.
        # Subreflector is the branch closer to F1.
        # So vertex is at Center + a (since F1 is at Center + c).
        # Yes, vertex at Fm/2 + a.
        self.sub_vertex_z_global = self.hyperbola_center_z + self.a_hyp 

    def report(self):
        report_str = f"""
Cassegrain Antenna Design Report
================================
Frequency:          {self.freq/1e9:.2f} GHz
Wavelength:         {self.wavelength*1000:.2f} mm

Main Reflector:
  Diameter (Dm):    {self.Dm:.2f} m
  Focal Length (Fm):{self.Fm:.2f} m
  F/D Ratio:        {self.Fm/self.Dm:.2f}
  Depth:            {self.depth_main*1000:.2f} mm

Sub Reflector:
  Diameter (Ds):    {self.Ds:.2f} m
  Diameter Ratio:   {self.Ds/self.Dm:.2f}
  Vertex Position:  {self.sub_vertex_z_global:.4f} m (from Main Vertex)
  Eccentricity (e): {self.eccentricity:.2f}
  Magnification (M):{self.Magnification:.2f}

System:
  Equivalent Focal Length (Fe): {self.Fe:.2f} m
  Equivalent F/D:   {self.Fe/self.Dm:.2f}
  Approx. Gain:     {self.Gain_dBi:.2f} dBi
  Feed Position:    {self.F2_z:.2f} m ( Assumed at Main Vertex )
        """
        return report_str

    def plot_geometry(self, num_rays=11):
        """
        Visualize the Cassegrain antenna geometry and ray tracing.
        """
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            import matplotlib.patches as patches
        except ImportError:
            print("Matplotlib is required for visualization.")
            return

        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 1. Plot Main Reflector (Parabola)
        # z = r^2 / (4 * Fm)
        # y-axis in plot will be 'r' (radial distance), x-axis will be 'z' (axial distance)
        # Actually usually z is horizontal (optical axis) and y is vertical (aperture).
        
        z_main = np.linspace(0, self.depth_main, 100)
        # r = sqrt(4 * Fm * z)
        r_main = np.sqrt(4 * self.Fm * z_main)
        
        # Plot both upper and lower halves
        ax.plot(z_main, r_main, 'b-', label='Main Reflector')
        ax.plot(z_main, -r_main, 'b-')
        
        # 2. Plot Sub Reflector (Hyperbola)
        # Equation: (z - center)^2 / a^2 - r^2 / b^2 = 1
        # We need the branch valid for the subreflector.
        # It extends from the vertex (close to F1) outwards until it hits the diameter Ds.
        
        # Vertex z position is self.sub_vertex_z_global
        # We plot until r = Ds/2
        
        r_sub = np.linspace(0, self.Ds/2, 50)
        # Solve for z: (z - center)^2 = a^2 * (1 + r^2/b^2)
        # z = center +/- a * sqrt(1 + r^2/b^2)
        # We want the branch closer to F1 (which is at z=Fm). 
        # Center is Fm/2. F1 is Center + c.
        # Vertex is Center + a. So we want the '+' root.
        
        z_sub = self.hyperbola_center_z + self.a_hyp * np.sqrt(1 + r_sub**2 / self.b_hyp**2)
        
        ax.plot(z_sub, r_sub, 'r-', label='Sub Reflector')
        ax.plot(z_sub, -r_sub, 'r-')
        
        # 3. Ray Tracing
        # Incoming rays parallel to z-axis (from +infinity or far field)
        # Wait, if main dish vertex is at 0 and it opens to +z...
        # Rays coming from +infinity? No, usually rays come from sky.
        # If Dish points up (+z), rays come from +infinity moving to -z?
        # If rays move -z, they hit the INSIDE of the parabola?
        # Parabola z = r^2/4F.
        # If rays come from +z, they hit at (r, r^2/4F).
        # They reflect to Focus (0,0,F).
        # This works. Disadvantage: Feed is at 0. Focus at F.
        
        r_rays = np.linspace(self.Ds/2 * 1.1, self.Dm/2, num_rays) # Avoid blockage region
        
        for r in r_rays:
            # Point on main dish
            z_m = r**2 / (4 * self.Fm)
            
            # Incoming ray (from right/inf)
            ax.plot([self.Fm*1.2, z_m], [r, r], 'g--', alpha=0.3) 
            ax.plot([self.Fm*1.2, z_m], [-r, -r], 'g--', alpha=0.3)
            
            # Reflected ray (Main -> Sub)
            # Targets Virtual Focus F1 (at z=Fm)
            # But intercepts Sub-reflector.
            # We need to find intersection with Sub-reflector.
            # Ray line equation: passes (z_m, r) and (Fm, 0)
            # Slope m_ray = (0 - r) / (self.Fm - z_m)
            # eq: y - 0 = m_ray * (x - Fm)  => y = m_ray * (z - Fm)
            
            # Intersection with Hyperbola:
            # (z - center)^2 / a^2 - y^2 / b^2 = 1
            # Substitute y: (z - center)^2 / a^2 - [m_ray * (z - Fm)]^2 / b^2 = 1
            # Solve for z.
            
            m_ray = -r / (self.Fm - z_m)
            
            # Define quadratic A_q z^2 + B_q z + C_q = 0
            # Term 1: (z^2 - 2*z*center + center^2) / a^2
            # Term 2: - (m^2 * (z^2 - 2*z*Fm + Fm^2)) / b^2
            
            A_q = (1/self.a_hyp**2) - (m_ray**2 / self.b_hyp**2)
            B_q = (-2*self.hyperbola_center_z / self.a_hyp**2) - (m_ray**2 * -2 * self.Fm / self.b_hyp**2)
            C_q = (self.hyperbola_center_z**2 / self.a_hyp**2) - (m_ray**2 * self.Fm**2 / self.b_hyp**2) - 1
            
            roots = np.roots([A_q, B_q, C_q])
            
            # We want the root that corresponds to the subreflector z-range
            # z_sub should be approx self.sub_vertex_z_global
            # Usually the valid root is the one closest to sub_vertex
            
            valid_z = []
            for z_sol in roots:
                # Check if it's on the correct branch (z > center) and within logical bounds
                if z_sol > self.hyperbola_center_z and z_sol < max(z_sub) + 0.1:
                    valid_z.append(z_sol)
            
            if valid_z:
                z_int = valid_z[0] # Pick first valid
                # Recalculate y_int
                y_int = m_ray * (z_int - self.Fm)
                # Since we are doing both +r and -r, and m_ray depends on sign of r...
                # actually m_ray preserves sign? r is positive in loop.
                # y_int should be positive.
                
                # Plot Main to Sub
                ax.plot([z_m, z_int], [r, abs(y_int)], 'g-', alpha=0.5)
                ax.plot([z_m, z_int], [-r, -abs(y_int)], 'g-', alpha=0.5)
                
                # Plot Sub to Feed (F2 at 0,0)
                ax.plot([z_int, 0], [abs(y_int), 0], 'g-', alpha=0.5)
                ax.plot([z_int, 0], [-abs(y_int), 0], 'g-', alpha=0.5)

        # Plot Foci
        ax.plot(self.Fm, 0, 'ko', label='Virtual Focus F1')
        ax.plot(0, 0, 'ko', markerfacecolor='white', label='Feed F2')

        ax.set_aspect('equal')
        ax.set_xlabel('Z (m) [Axial]')
        ax.set_ylabel('Y (m) [Aperture]')
        ax.set_title(f'Cassegrain Antenna Geometry (D={self.Dm}m, F/D={self.Fm/self.Dm:.2f})')
        ax.grid(True)
        ax.legend()
        
        if hasattr(self, 'save_plot') and self.save_plot:
            plt.savefig(self.save_plot)
            print(f"Plot saved to {self.save_plot}")
        else:
            plt.show()

    def visualize_defocus(self, dz_sub=0.0, dy_sub=0.0, dz_feed=0.0, dy_feed=0.0, num_rays=11):
        """
        Visualize the effect of defocusing (position errors).
        
        Args:
            dz_sub: Axial displacement of sub-reflector (m)
            dy_sub: Lateral displacement of sub-reflector (m)
            dz_feed: Axial displacement of feed (m)
            dy_feed: Lateral displacement of feed (m)
        """
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            return

        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 1. Plot Main Reflector (Fixed)
        z_main = np.linspace(0, self.depth_main, 100)
        r_main = np.sqrt(4 * self.Fm * z_main)
        ax.plot(z_main, r_main, 'b-', label='Main Reflector')
        ax.plot(z_main, -r_main, 'b-')
        
        # 2. Plot Shifted Sub Reflector
        # Original: (z - center)^2 / a^2 - r^2 / b^2 = 1, z > center
        # Shifted: Replace z with (z - dz_sub), r with (y - dy_sub) for the top interactions
        # Note: In 2D, we treat 'r' as 'y'. The profile shifts.
        
        t = np.linspace(-self.Ds/2, self.Ds/2, 100) # Parameter usually y
        # But for hyperbola z is function of y.
        # z_loc = center + a * sqrt(1 + y_loc^2/b^2)
        # Shifted z: z_shifted = z_loc + dz_sub
        # Shifted y: y_shifted = y_loc + dy_sub
        # We plot the curve (z_shifted, y_shifted)
        
        # Generating points for the unshifted subreflector profile
        y_vals = np.linspace(-self.Ds/2, self.Ds/2, 100)
        z_vals = self.hyperbola_center_z + self.a_hyp * np.sqrt(1 + y_vals**2 / self.b_hyp**2)
        
        # Apply shift
        ax.plot(z_vals + dz_sub, y_vals + dy_sub, 'r-', label='Sub Reflector (Defocused)')
        
        # 3. Ray Tracing with Reflection
        # Rays come from infinity (Main Dish Reflection is assumed perfect for now, targeting F1)
        # Ray starts at Main Dish: (z_m, r)
        # Direction: Towards F1 (Fm, 0). Unit vector d1.
        # Check intersection with Shifted Subreflector.
        
        r_rays = np.linspace(self.Ds/2 * 1.1, self.Dm/2, num_rays) # Top half rays
        
        for r in r_rays:
            z_m = r**2 / (4 * self.Fm)
            
            # Incoming Ray Vector (Main -> Focus F1)
            # Start: P0 = (z_m, r)
            # Target (virtual): F1 = (self.Fm, 0)
            # Direction V = F1 - P0 = (self.Fm - z_m, -r)
            V = np.array([self.Fm - z_m, -r])
            V_norm = V / np.linalg.norm(V)
            
            # Plot Incoming Ray (Main to approx intersection)
            # We need to find exact intersection with shifted subreflector to get Normal.
            # Ray: P(t) = P0 + V * t
            # Surface: ((z - dz_sub) - center)^2/a^2 - (y - dy_sub)^2/b^2 = 1
            # Substitute P(t) into Surface equation -> Quadratic for t.
            # Pz(t) = z_m + Vz*t
            # Py(t) = r + Vy*t
            # eq: ( (Pz - dz - center)/a )^2 - ( (Py - dy)/b )^2 = 1
            
            Z_offset = self.hyperbola_center_z + dz_sub
            Y_offset = dy_sub
            
            # Coefficients for A*t^2 + B*t + C = 0
            # Term 1: ( (z_m - Z_offset + Vz*t) / a )^2 
            #       = (1/a^2) * [ (z_m-Z_offset)^2 + 2(z_m-Z_offset)Vz*t + Vz^2*t^2 ]
            # Term 2: ( (r - Y_offset + Vy*t) / b )^2
            #       = (1/b^2) * [ (r-Y_offset)^2 + 2(r-Y_offset)Vy*t + Vy^2*t^2 ]
            
            dz_0 = z_m - Z_offset
            dy_0 = r - Y_offset
            
            Coeff_A = (V[0]**2 / self.a_hyp**2) - (V[1]**2 / self.b_hyp**2)
            Coeff_B = 2 * ( (dz_0 * V[0] / self.a_hyp**2) - (dy_0 * V[1] / self.b_hyp**2) )
            Coeff_C = (dz_0**2 / self.a_hyp**2) - (dy_0**2 / self.b_hyp**2) - 1
            
            roots = np.roots([Coeff_A, Coeff_B, Coeff_C])
            
            # Find closest positive t (ray goes forward)
            valid_t = [t for t in roots if t > 0]
            if not valid_t:
                continue
            
            t_int = min(valid_t)
            P_int = np.array([z_m, r]) + V * t_int
            
            ax.plot([z_m, P_int[0]], [r, P_int[1]], 'g-', alpha=0.3)
            
            # Calculate Normal at Intersection P_int
            # Gradient of F(z,y) = ((z-Z_off)/a)^2 - ((y-Y_off)/b)^2 - 1
            # n_z = 2*(z - Z_off)/a^2
            # n_y = -2*(y - Y_off)/b^2
            
            n = np.array([
                2 * (P_int[0] - Z_offset) / self.a_hyp**2,
                -2 * (P_int[1] - Y_offset) / self.b_hyp**2
            ])
            n_norm = n / np.linalg.norm(n)
            
            # Ensure normal points opposite to incoming ray (for reflection calc)
            if np.dot(V_norm, n_norm) > 0:
                n_norm = -n_norm
            
            # Reflected Vector R = V - 2(V.n)n
            R = V_norm - 2 * np.dot(V_norm, n_norm) * n_norm
            
            # Plot Reflected Ray
            # It should go towards F2 (0,0) if perfect.
            # Plot a segment of length similar to distance to feed
            dist_to_feed = np.linalg.norm(P_int - np.array([dz_feed, dy_feed])) # approx
            P_end = P_int + R * (dist_to_feed * 1.5)
            
            ax.plot([P_int[0], P_end[0]], [P_int[1], P_end[1]], 'm-', alpha=0.6)

        # Plot Feed (Shifted)
        ax.plot(dz_feed, dy_feed, 'ko', markerfacecolor='yellow', label='Feed (Target)')
        ax.plot(self.Fm, 0, 'kx', alpha=0.3, label='Virtual Focus F1')

        ax.set_aspect('equal')
        ax.set_xlabel('Z (m)')
        ax.set_ylabel('Y (m)')
        title = f'Defocused: Sub(dz={dz_sub}, dy={dy_sub}), Feed(dz={dz_feed}, dy={dy_feed})'
        ax.set_title(title)
        ax.grid(True)
        ax.legend(loc='upper right')
        
        plt.tight_layout()
        if hasattr(self, 'save_plot') and self.save_plot:
            base, ext = os.path.splitext(self.save_plot)
            fname = f"{base}_defocus{ext}"
            plt.savefig(fname)
            print(f"Defocus plot saved to {fname}")
        else:
            plt.show()

if __name__ == "__main__":
    import os
    # Example Design
    # 14.5 GHz (Ku band), 1.2m Diameter, F/D 0.4 main, Sub 0.15 ratio
    design = CassegrainDesigner(14.5e9, 1.2, 0.4, 0.15)
    print(design.report())
    
    # Enable saving for non-interactive environments
    design.save_plot = 'antenna_design.png'
    design.plot_geometry()
    
    # Visualize Defocusing
    # Case 1: Subreflector shifted axially by 2cm
    design.visualize_defocus(dz_sub=0.02)
    
    # Case 2: Feed shifted laterally by 5cm
    # design.visualize_defocus(dy_feed=0.05)
