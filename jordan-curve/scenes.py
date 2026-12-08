"""Original silent scenes for live narration. Sources: REFERENCES.md."""
from pathlib import Path
import json
import numpy as np
import manimpango
from manim import *
from geometry import (koch_polygon, curve_point, curve_points, boundary_example,
                      sphere_loop, project3, stereographic, retract, CENTER,
                      jagged_polygon, osgood_polygon, inverse_stereographic)

for face in Path(__file__).with_name('fonts').glob('*.otf'):
    if not manimpango.register_font(str(face)):
        raise RuntimeError(f'Could not register {face}')
if 'CMU Serif' not in manimpango.list_fonts():
    raise RuntimeError('CMU Serif is required; see fonts/.')

BG = '#000000'
BLUE = '#58C4DD'
TEAL = '#5CD0B3'
GOLD = '#F0AC5F'
YELLOW = '#FFFF00'
RED = '#FC6255'
GREY = '#888888'
INK = '#FFFFFF'
config.background_color = BG


def label(words, pos=ORIGIN, size=34, color=INK, width=12.5):
    text_class = MarkupText if '<sub>' in words or '<sup>' in words else Text
    m = text_class(words, font='CMU Serif', font_size=size, color=color, line_spacing=1.15)
    if m.width > width:
        m.scale_to_fit_width(width)
    return m.move_to(pos)


def path(points, color=BLUE, width=4, close=False):
    points = np.asarray(points)
    if close:
        points = np.vstack([points, points[0]])
    return VMobject(stroke_color=color, stroke_width=width, fill_opacity=0).set_points_as_corners(points)


def sphere_mesh(center=ORIGIN, radius=2.2, project=project3):
    lines = VGroup()
    for lat in np.linspace(-np.pi/2+.18,np.pi/2-.18,9):
        pts = [[np.cos(lat)*np.cos(t),np.cos(lat)*np.sin(t),np.sin(lat)] for t in np.linspace(0,TAU,121)]
        lines.add(path(center+radius*project(pts),BLUE,1).set_stroke(opacity=.3))
    for az in np.linspace(0,TAU,12,endpoint=False):
        pts = [[np.cos(t)*np.cos(az),np.cos(t)*np.sin(az),np.sin(t)] for t in np.linspace(-PI/2,PI/2,101)]
        lines.add(path(center+radius*project(pts),BLUE,1).set_stroke(opacity=.25))
    return VGroup(Circle(radius=radius,color=BLUE,stroke_width=1.4,fill_color=BLUE,fill_opacity=.045).move_to(center),lines)


def omitted(point, color=RED):
    return Circle(radius=.065,stroke_color=color,stroke_width=3,fill_color=BG,fill_opacity=1).move_to(point)


CITATIONS = {
    'Opening': 'Munkres, Chapter 10 and §61 introductions',
    'ProofRoute': 'Munkres, Theorems 61.3, 63.1, 63.2 and 63.4',
    'JordanStatement': 'Definition: Munkres, §61, p. 379     Theorem 63.4, p. 390',
    'CircleLoops': 'π₁(S¹) ≅ ℤ: covered in class     Helix and lifting: Munkres, §§53–54',
    'SphereLoops': 'Definition: Munkres, §52     Sphere theorem: Theorem 59.3, p. 369',
    'JordanSeparation': 'Munkres, Theorem 61.3, p. 379',
    'ProofTools': 'Homeomorphisms and deformation retracts preserve π₁ (covered in class); Munkres §§58–59',
    'ComplexAnalysis': 'Munkres §65; NIST DLMF §1.9(iii), Cauchy integral formula',
    'GraphicsApplication': 'W3C, SVG 2, §13.4.2: fill rules',
    'RoboticsApplication': 'LaValle, Planning Algorithms, §6.2',
    'SegmentationApplication': 'Chan, Sandberg and Vese (2000), Active Contours without Edges, §1',
    'LoopTheorem': 'Munkres, Theorem 63.1(a),(c), p. 385',
    'StereographicProjection': 'Munkres, Theorem 59.3, Step 1, p. 369',
    'DeformationRetract': 'Example and deformation retract theorem (covered in class)     Munkres, Theorem 58.2',
    'ArcNonseparation': 'Munkres, Theorem 63.2, p. 389',
    'TwoArcs': 'Munkres, Theorem 63.4, Step 1, p. 391',
    'NoThirdComponent': 'Munkres, Theorem 63.1(a),(c), p. 385; Theorem 63.4, p. 391',
    'CommonBoundary': 'Munkres, Theorem 63.4, Step 2 and Figure 63.4, pp. 391–392',
    'WindingApplication': 'Munkres, §65, pp. 398–399; Theorem 65.2, p. 401',
    'Closing': 'Munkres, Theorem 63.4, p. 390',
}


class TalkScene(Scene):
    def setup(self):
        super().setup()
        self.still_times={}
        self.cite(CITATIONS[type(self).__name__])

    def cite(self, words):
        old=getattr(self, 'source_line', None)
        changing=old is not None and getattr(self, 'current_cue', None) is not None
        if changing:
            self.play(FadeOut(old),run_time=.35)
        elif old is not None:
            self.remove(old)
        self.source_line=label(words, DOWN*3.76, size=18, color='#BBBBBB', width=13.1)
        if isinstance(self, ThreeDScene):
            self.add_fixed_in_frame_mobjects(self.source_line)
        else:
            self.add(self.source_line)
        if changing:
            self.remove(self.source_line)
            self.play(FadeIn(self.source_line),run_time=.45)

    def cue(self, words, color=INK, hold=2.5):
        new = label(words,UP*3.25,size=36,color=color)
        if isinstance(self, ThreeDScene):
            self.add_fixed_in_frame_mobjects(new)
            self.remove(new)
        old = getattr(self,'current_cue',None)
        if old is None:
            self.play(FadeIn(new,shift=UP*.12),run_time=.6)
        else:
            self.play(FadeOut(old,shift=UP*.12),run_time=.65)
            self.play(FadeIn(new,shift=UP*.12),run_time=.8)
        self.current_cue=new
        self.wait(hold)
        return new

    def clear_cue(self):
        if getattr(self,'current_cue',None) is not None:
            self.play(FadeOut(self.current_cue),run_time=.4)
            self.current_cue=None

    def still(self,name):
        output=Path('artifacts/stills');output.mkdir(parents=True,exist_ok=True)
        self.still_times[name]=float(self.renderer.time)
        # Extract the actual encoded frame after rendering; avoid a second camera capture.
        (output/f'{type(self).__name__}.json').write_text(json.dumps(self.still_times))

    def trace(self,points,color=YELLOW,duration=3):
        route=path(points,color,3)
        dot=Dot(points[0],radius=.075,color=color)
        self.play(FadeIn(dot),run_time=.6)
        self.play(Create(route),MoveAlongPath(dot,route),run_time=duration,rate_func=linear)
        self.play(FadeOut(dot),run_time=.5)
        return route


    def statement(self, words, pos=RIGHT*3.4, size=29, color=INK, width=5.7, hold=4):
        old=getattr(self,'current_statement',None)
        new=label(words,pos,size,color,width)
        if isinstance(self,ThreeDScene):
            self.add_fixed_in_frame_mobjects(new);self.remove(new)
        if old is not None:
            self.play(FadeOut(old),run_time=.7)
        self.play(FadeIn(new),run_time=.9)
        self.current_statement=new
        self.wait(hold)
        return new

    def clear_statement(self):
        if getattr(self,'current_statement',None) is not None:
            self.play(FadeOut(self.current_statement),run_time=.7)
            self.current_statement=None


def neighborhood(point, radius, color=INK):
    return DashedVMobject(Circle(radius=radius,color=color,stroke_width=1.7),
                         num_dashes=48,dashed_ratio=.45).move_to(point)


def chart_tag():
    return label('Planar chart of S²',[-4.7,-2.9,0],size=22,color=GREY,width=3.3)


class Opening(TalkScene):
    def construct(self):
        c=path(curve_points()*1.05,BLUE,4)
        self.play(Create(c),run_time=1.5)
        title=label('The Jordan Curve Theorem',UP*2.8,size=48)
        credits=Path(__file__).with_name('credits.json')
        presenters=json.loads(credits.read_text())['presenters'] if credits.exists() else 'Bilol Abdilxayev'
        names=label(presenters,DOWN*2.75,size=29)
        course=label('MATH409  ·  December 9, 2026',DOWN*3.35,size=23,color=GREY)
        self.play(FadeIn(title),FadeIn(names),FadeIn(course),run_time=1.5)
        self.wait(.5);self.still('01_title')
        self.play(FadeOut(names),FadeOut(course),c.animate.scale(.65).shift(LEFT*3.8),run_time=1.5)
        hist=label('Camille Jordan → Oswald Veblen (1905)',[2, .6,0],size=31,width=6.9)
        desc=label('Separation in the plane\nProof using fundamental groups',[2,-.7,0],size=34,width=6.9)
        self.play(FadeIn(hist),run_time=1);self.wait(.5)
        self.play(FadeIn(desc),run_time=1);self.wait(2);self.still('02_history')


class ProofRoute(TalkScene):
    def construct(self):
        self.cite('Munkres, Theorems 61.3, 63.1, 63.2 and 63.4')
        self.cue('Proof structure',hold=.5)
        self.statement('Step 1: precisely two components.\n61.3 gives at least two; 63.1 excludes a third.\n\nStep 2: bd W₁ = C = bd W₂.\n63.2 supplies paths avoiding a prescribed arc.',pos=ORIGIN,width=12,size=31,hold=3)
        self.still('07_proof_route')


class JordanStatement(TalkScene):
    def construct(self):
        self.cue('Simple closed curves and components',hold=1)
        definition=VGroup(
            label('A simple closed curve C is homeomorphic to S¹.',[0,1.6,0],size=35,width=12),
            label('Given a topological space (X, T), define',[0,.55,0],size=32,width=12),
            label('x ∼ y  ⇔  ∃ a connected A ⊆ X with x, y ∈ A.',[0,-.1,0],size=34,width=12),
            label('The equivalence class [x] is a connected component of X.',[0,-.85,0],size=32,width=12),
            label('(covered in class)',[0,-1.45,0],size=23,color=GREY,width=12))
        self.play(FadeIn(definition),run_time=.8);self.wait(2)
        self.still('03_simple_closed_curve')
        self.play(FadeOut(definition),run_time=.8)
        self.cue('Jordan Curve Theorem · Theorem 63.4',hold=1)
        formal=label('Let C ⊂ S² be homeomorphic to S¹.\nS² − C has exactly two components W₁ and W₂,\nand bd W₁ = C = bd W₂.',[0,.6,0],size=37,width=12)
        self.play(FadeIn(formal),run_time=1);self.wait(3)
        self.still('06a_formal_theorem')
        self.play(FadeOut(formal),run_time=1)
        center=LEFT*3.3
        sphere=sphere_mesh(center,1.9)
        cp=curve_points()/2.2
        c=path(center+1.9*project3(inverse_stereographic(cp)),BLUE,5)
        self.play(FadeIn(sphere),Create(c),run_time=3)
        self.cue('The conclusion has two parts.',hold=1)
        self.play(FadeOut(sphere),Transform(c,path(curve_points()*.9+center,BLUE,5)),run_time=2)
        fill=path(curve_points()*.9+center,TEAL,0,True).set_fill(TEAL,.16)
        w1=label('W₁',center+[-.5,-.65,0],color=TEAL)
        w2=label('W₂',center+[2.2,-1.8,0],color=GOLD)
        self.play(FadeIn(chart_tag()),run_time=.8)
        self.play(FadeIn(fill),FadeIn(w1),FadeIn(w2),run_time=1.3)
        self.statement('1. Exactly two components\n\nW₁ and W₂ are open in S².',hold=3)
        x=curve_point(.65)*.9+center
        nb=neighborhood(x,.42)
        self.play(Create(nb),FadeIn(Dot(x,color=WHITE)),run_time=1)
        for f in [.82,1.18]:
            self.play(FadeIn(Dot(curve_point(.65,f)*.9+center,color=TEAL if f<1 else GOLD)),run_time=.8)
        self.statement('2. The entire C is the\nboundary of each component.\n\nbd W₁ = C = bd W₂',hold=3)
        self.still('06_jordan_statement')


class CircleLoops(TalkScene, ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65*DEGREES, theta=-90*DEGREES, zoom=.78)
        self.cue('Recall: π₁(S¹, p) ≅ ℤ',hold=.5)
        center=np.array([-3.,0.,.2])
        def h(t):
            return center+np.array([1.25*np.cos(TAU*t),1.25*np.sin(TAU*t),1.1*t+.2])
        plane_center=np.array([-2.4,-2.15,0.])
        def down(t):
            return plane_center+.9*np.array([np.cos(TAU*t),np.sin(TAU*t),0])
        for n in range(-3,4):
            np.testing.assert_allclose(down(n),down(0),atol=1e-12)
            np.testing.assert_allclose(h(n)-h(0),[0,0,1.1*n],atol=1e-12)
        helix=ParametricFunction(h,t_range=[-.6,2.8],color=BLUE,stroke_width=3).set_stroke(opacity=.45)
        extensions=VGroup(*[Arrow(h(t),h(t+d),buff=0,color=BLUE,stroke_width=2,max_tip_length_to_length_ratio=.3) for t,d in [(-.6,-.12),(2.8,.12)]])
        circle=Circle(radius=.9,color=TEAL,stroke_width=4).move_to(plane_center)
        plane=VGroup()
        for v in np.linspace(-1.1,1.1,5):
            plane.add(Line(plane_center+[v,-1.1,0],plane_center+[v,1.1,0],color=GREY,stroke_width=.6),Line(plane_center+[-1.1,v,0],plane_center+[1.1,v,0],color=GREY,stroke_width=.6))
        plane.set_stroke(opacity=.3)
        mapping=Arrow([-2.4,-.55,0],[-2.4,-1,0],buff=0,color=GREY,stroke_width=2)
        self.add_fixed_in_frame_mobjects(plane,circle,mapping)
        self.remove(plane,circle,mapping)
        self.play(Create(helix),FadeIn(extensions),FadeIn(plane),Create(circle),FadeIn(mapping),run_time=1.95)
        def fixed(words,pos,size=30,color=INK):
            obj=label(words,pos,size=size,color=color,width=5.4)
            self.add_fixed_in_frame_mobjects(obj);self.remove(obj)
            self.play(FadeIn(obj),run_time=.7)
            return obj
        expl=fixed('The helix continues\nin both directions',[3.1,1.5,0],28)
        base=fixed('Projection onto S¹\nPlane shown face on',[3.1,-1.5,0],28,TEAL)
        t=ValueTracker(0)
        lifted=always_redraw(lambda:Dot3D(h(t.get_value()),radius=.065,color=YELLOW,resolution=(6,8)))
        projected=Dot(down(0),radius=.06,color=YELLOW)
        projected.add_updater(lambda m:m.move_to(down(t.get_value())))
        self.add_fixed_in_frame_mobjects(projected);self.remove(projected)
        trace=always_redraw(lambda:ParametricFunction(h,t_range=[0,max(.0001,t.get_value())],color=YELLOW,stroke_width=5))
        self.add(trace)
        self.play(FadeIn(lifted),FadeIn(projected),run_time=.9)
        base_label=label('p',down(0)+RIGHT*.22,size=24,color=TEAL)
        self.add_fixed_in_frame_mobjects(base_label);self.remove(base_label)
        self.play(FadeIn(base_label),run_time=1)
        def level(n):
            marker=Dot3D(h(n),radius=.045,color=WHITE,resolution=(6,8))
            numeral=label(str(n),h(n)+RIGHT*.28,size=21)
            self.add_fixed_orientation_mobjects(numeral);self.remove(numeral)
            self.play(FadeIn(marker),FadeIn(numeral),run_time=.7)
        level(0)
        self.cue('Each turn projects to one traversal of the circle.',hold=.5)
        self.play(t.animate.set_value(1),run_time=3.25,rate_func=linear)
        level(1)
        self.play(FadeOut(expl),run_time=1)
        number=fixed('Lift ends at level 1',[3.1,.5,0],33,YELLOW)
        self.wait(.6);self.still('08_circle_integer')
        self.cue('For any loop starting at p, the endpoint level is an integer.',hold=.5)
        self.play(FadeOut(number),FadeOut(base),run_time=1)
        summary=fixed('…  −2  −1   0   1   2  …',[3.1,.7,0],36,YELLOW)
        explanation=fixed('The integer n(f) records\nthe homotopy class of f',[3.1,-.5,0],30)
        self.wait(1);self.still('09_lift_integer')
        self.cue('Path multiplication corresponds to addition in ℤ.',hold=.5)
        formula=fixed('f ∗ g  ↦  n(f) + n(g)',[3.1,-2,0],30)
        self.wait(2.6);self.still('09a_path_multiplication')
        self.cue('Next: the sphere with two points removed',hold=1.5)
        self.still('09b_circle_use')


class SphereLoops(TalkScene):
    def construct(self):
        self.cue('Recall: Sⁿ is simply connected for n ≥ 2',hold=.2)
        center=LEFT*3.3
        sphere=sphere_mesh(center,1.8)
        theta=np.linspace(0,TAU,201);s=ValueTracker(0)
        loop=always_redraw(lambda:path(center+1.8*project3(np.array([sphere_loop(s.get_value(),t) for t in theta])),YELLOW,5))
        p=center+1.8*project3(np.array([1,0,0]))
        definition=label('Sⁿ is path connected.\nπ₁(Sⁿ, p) = {e}.\n\nOur proof concerns S² − {p,q},\nwhose group is different.',RIGHT*3.3,size=29,width=5.7)
        self.play(FadeIn(sphere),FadeIn(loop),FadeIn(Dot(p,color=WHITE)),FadeIn(label('p',p+[.2,-.25,0],size=25)),FadeIn(definition),run_time=1.2)
        self.play(s.animate.set_value(1),run_time=4)
        self.wait(3);self.still('12_simply_connected')


class StereographicProjection(TalkScene, ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=70*DEGREES,theta=-90*DEGREES,zoom=.9)
        self.cue('Stereographic projection',hold=1)
        center=np.array([-3.,0.,0.]);r=1.75
        mesh=VGroup()
        for lat in np.linspace(-1.35,1.35,8):
            mesh.add(ParametricFunction(lambda t,lat=lat:center+r*np.array([np.cos(lat)*np.cos(t),np.cos(lat)*np.sin(t),np.sin(lat)]),t_range=[0,TAU],color=BLUE,stroke_width=1.1))
        for az in np.linspace(0,TAU,12,endpoint=False):
            mesh.add(ParametricFunction(lambda t,az=az:center+r*np.array([np.cos(t)*np.cos(az),np.cos(t)*np.sin(az),np.sin(t)]),t_range=[-PI/2,PI/2],color=BLUE,stroke_width=1))
        mesh.set_stroke(opacity=.45)
        grid=VGroup()
        for v in np.linspace(-1.6,1.6,9):
            grid.add(Line(center+r*np.array([v,-1.6,0]),center+r*np.array([v,1.6,0]),color=GREY,stroke_width=.7),Line(center+r*np.array([-1.6,v,0]),center+r*np.array([1.6,v,0]),color=GREY,stroke_width=.7))
        grid.set_stroke(opacity=.5)
        self.play(Create(grid),Create(mesh),run_time=1.5)
        legend=VGroup(label('x on S²',[-4.6,-2.65,0],size=25,color=YELLOW),label('f(x) in the plane',[-2,-2.65,0],size=25,color=TEAL))
        self.add_fixed_in_frame_mobjects(legend);self.remove(legend)
        self.play(FadeIn(legend),run_time=.9)
        north=center+r*OUT;south=center-r*OUT
        pole=Circle(radius=.07,color=RED,fill_color=BG,fill_opacity=1).move_to(north)
        pole_label=label('p',north+LEFT*.25+UP*.2,size=25,color=RED)
        self.add_fixed_orientation_mobjects(pole,pole_label);self.remove(pole,pole_label)
        self.play(FadeIn(pole),FadeIn(pole_label),run_time=.9)
        self.statement('p = (0, 0, 1) is omitted.\n\nThe plane is x₃ = 0.\n\nf: S² − {p} → ℝ²',pos=[3.5,.7,0],size=30,hold=1.5)
        angle=ValueTracker(2.35)
        point=lambda:np.array([np.sin(angle.get_value())*.55,np.sin(angle.get_value())*.83516465,np.cos(angle.get_value())])
        pos=lambda:center+r*point()
        target=lambda:center+r*stereographic(point())
        dot=always_redraw(lambda:Dot3D(pos(),radius=.06,color=YELLOW,resolution=(6,8)))
        image_dot=always_redraw(lambda:Dot3D(target(),radius=.065,color=TEAL,resolution=(6,8)))
        ray=always_redraw(lambda:Line(north,pos() if point()[2]<0 else target(),color=YELLOW,stroke_width=2))
        self.play(FadeIn(dot),FadeIn(image_dot),FadeIn(ray),run_time=1)
        self.play(angle.animate.set_value(1.05),run_time=2.5)
        self.move_camera(phi=76*DEGREES,theta=-115*DEGREES,run_time=1.8)
        self.statement('f(x₁, x₂, x₃)\n= (x₁, x₂)/(1 − x₃)\n\nContinuous on S² − {p}',pos=[3.5,.7,0],size=30,hold=1.5)
        self.still('13_stereographic')
        self.play(angle.animate.set_value(2.05),run_time=1.8)
        self.statement('Inverse g: ℝ² → S² − {p}\ng(y) = (t(y)y, 1 − t(y))\nt(y) = 2/(1 + ‖y‖²)\n\nf ∘ g = id;  g ∘ f = id\nBoth maps are continuous.',pos=[3.5,.4,0],size=28,hold=1.95)
        self.move_camera(phi=68*DEGREES,theta=-85*DEGREES,run_time=1.5)
        self.still('13a_projection_inverse')
        self.play(FadeOut(dot),FadeOut(image_dot),FadeOut(ray),run_time=1)
        q=omitted(south,color=GOLD)
        south_hole=omitted(south,color=GOLD)
        q_label=label('q',south+LEFT*.24,size=25,color=GOLD)
        self.add_fixed_orientation_mobjects(q,south_hole,q_label)
        self.remove(q,south_hole,q_label)
        self.play(FadeIn(q),FadeIn(south_hole),FadeIn(q_label),run_time=1)
        self.play(q.animate.move_to(center),run_time=1.5)
        self.statement('q = (0, 0, −1);  f(q) = 0\n\nS² − {p, q} is homeomorphic\nto ℝ² − {0}.',pos=[3.5,.5,0],size=29,hold=1.5)
        self.cue('Deleting q also deletes its image, 0.',hold=.6)
        self.still('14_two_punctures')
        self.statement('For any distinct p and q:\nrotate p, project, translate f(q).\nS² − p − q is homeomorphic to ℝ² − {0}.\n\nTheir fundamental groups are isomorphic.\nHomeomorphism result: class',pos=[3.5,.5,0],size=27,hold=3.25)
        self.still('14a_arbitrary_punctures')


class DeformationRetract(TalkScene):
    def construct(self):
        self.cue('Deformation retraction',hold=1)
        center=LEFT*3.3;r=1.1
        unit=Circle(radius=r,color=YELLOW,stroke_width=4).move_to(center)
        hole=omitted(center)
        self.play(Create(unit),FadeIn(hole),run_time=1.5)
        self.statement('A ⊂ X is a deformation retract\nif a continuous H: X × I → X has\n\nH(x, 0) = x;  H(x, 1) ∈ A\nH(a, t) = a for every a ∈ A.',size=27,hold=3)
        self.still('15b_retraction_definition')
        s=ValueTracker(0)
        points=np.array([rad*np.array([np.cos(a),np.sin(a),0]) for a in np.linspace(0,TAU,16,endpoint=False) for rad in [.35,.7,1.5,1.9]])
        dots=VGroup(*[Dot(center+r*p,radius=.035,color=BLUE) for p in points])
        dots.add_updater(lambda m:[d.move_to(center+r*q) for d,q in zip(m,retract(points,s.get_value()))])
        self.play(FadeIn(dots),run_time=.9)
        self.statement('X = ℝ² − {0};  A = S¹\n\nH(x, t) = (1 − t)x + tx/‖x‖\n\nThe circle stays fixed.\nNo point reaches 0.\n\nExample covered in class',size=27,hold=1.95)
        self.play(s.animate.set_value(.65),run_time=3.25);self.still('15_retraction_in_motion')
        self.play(s.animate.set_value(1),run_time=2.6)
        self.statement('Theorem 58.2\nIf A is a deformation retract of X,\ninclusion A → X induces\nπ₁(A, a) ≅ π₁(X, a).',size=29,hold=1.8)
        self.still('15a_retract_theorem')
        self.clear_statement();self.play(FadeOut(dots),FadeOut(unit),FadeOut(hole),run_time=.8)
        self.cite('Homeomorphisms and π₁(S¹): covered in class     Munkres, Cor. 52.5; Thms. 58.2, 54.5')
        self.cue('The group needed in the proof',hold=1)
        lines=VGroup(label('π₁(S² − p − q, a)',[0,1.6,0],size=35),label('≅ π₁(ℝ² − {0}, f(a))',[0,.55,0],size=35),label('≅ π₁(S¹, r(f(a))) ≅ ℤ',[0,-.55,0],size=35,color=YELLOW))
        self.play(FadeIn(lines[0]),run_time=1);self.wait(.5)
        self.play(FadeIn(lines[1]),run_time=1);self.wait(.5)
        self.play(FadeIn(lines[2]),run_time=1);self.wait(1)
        purpose=label('π₁(S² − p − q, a) is infinite cyclic.',[0,-2.1,0],size=31)
        self.play(FadeIn(purpose),run_time=1);self.wait(2);self.still('16_group_chain')



class ProofTools(TalkScene):
    def construct(self):
        self.cue('The group needed in Step 1',hold=.5)
        center=LEFT*3.3
        sphere=sphere_mesh(center,1.8)
        north=center+1.8*project3([0,0,1]);south=center+1.8*project3([0,0,-1])
        holes=VGroup(omitted(north),omitted(south))
        names=VGroup(label('p',north+UP*.25,size=25),label('q',south+DOWN*.25,size=25))
        self.play(FadeIn(sphere),FadeIn(holes),FadeIn(names),run_time=1.5)
        self.statement('S² − p − q is homeomorphic\nto ℝ² − {0}.\n\nStereographic projection removes p;\nq becomes the missing plane point.',size=28,hold=2)
        grid=VGroup(*[Line(center+[x,-1.9,0],center+[x,1.9,0],color=GREY,stroke_width=.6) for x in np.linspace(-1.9,1.9,9)],*[Line(center+[-1.9,y,0],center+[1.9,y,0],color=GREY,stroke_width=.6) for y in np.linspace(-1.9,1.9,9)])
        self.play(FadeOut(sphere),FadeOut(holes),FadeOut(names),FadeIn(grid),FadeIn(omitted(center)),run_time=1.5)
        self.wait(3);self.still('16a_punctured_plane')
        circle=Circle(radius=1,color=BLUE,stroke_width=4).move_to(center)
        angles=np.linspace(0,TAU,20,endpoint=False)
        points=VGroup(*[Dot(center+r*np.array([np.cos(t),np.sin(t),0]),radius=.04,color=TEAL) for r in [.5,1.7] for t in angles])
        self.play(Create(circle),FadeIn(points),run_time=1)
        self.statement('ℝ² − {0} deformation retracts\nonto S¹ by radial motion.\n\nπ₁(S² − p − q, a) ≅ π₁(S¹) ≅ ℤ\n\nWe use that this group is\ninfinite cyclic.',size=28,hold=1)
        self.play(*[d.animate.move_to(center+(d.get_center()-center)/np.linalg.norm(d.get_center()-center)) for d in points],run_time=2)
        self.wait(3);self.still('16_group_chain')

class JordanSeparation(TalkScene):
    def construct(self):
        self.cue('Prerequisite: Jordan separation',hold=1)
        center=LEFT*3.3
        sphere=sphere_mesh(center,1.9)
        curve=path(center+1.9*project3(inverse_stereographic(curve_points()/2.2)),BLUE,5)
        self.play(FadeIn(sphere),Create(curve),run_time=2)
        self.statement('Theorem 61.3\n\nIf C is a simple closed curve in S²,\nthen S² − C is disconnected.\n\nThis gives at least two components.',size=28,hold=6)
        self.still('16_separation_theorem')


class LoopTheorem(TalkScene):
    def construct(self):
        self.cue('Theorem 63.1: what the two kinds of loops imply',hold=1)
        self.cite('Munkres, Theorem 63.1(a),(c), p. 385; diagrams adapted from Figures 63.1–63.2')
        # The lower loop and disconnected A follow the base diagram of Figure 63.2.
        center=LEFT*3.4
        a=center+DOWN*1.65;b=center+UP*1.65;ap=center+DOWN*.95
        t=np.linspace(0,1,121)
        alpha=np.array([center+[-1.55*np.sin(PI*u),-1.65*np.cos(PI*u),0] for u in t])
        beta=np.array([center+[1.55*np.sin(PI*u),1.65*np.cos(PI*u),0] for u in t])
        gamma=np.array([center+[-.62*np.sin(PI*u),-1.3-.35*np.cos(PI*u),0] for u in t])
        delta=np.array([center+[.62*np.sin(PI*u),-1.3+.35*np.cos(PI*u),0] for u in t])
        strips=VGroup(path(alpha,BLUE,30).set_stroke(opacity=.16),path(beta,GOLD,30).set_stroke(opacity=.16),path(gamma,BLUE,26).set_stroke(opacity=.16),path(delta,GOLD,26).set_stroke(opacity=.16))
        patches=VGroup(neighborhood(a,.22,TEAL),neighborhood(ap,.22,TEAL),neighborhood(b,.25,YELLOW))
        labels=VGroup(label('a',a+DOWN*.4,size=25),label("a'",ap+RIGHT*.85+UP*.3,size=25),label('b',b+UP*.4,size=25),label('A',center+[-2.1,-1.3,0],size=30,color=TEAL),label('B',b+RIGHT*.65,size=26,color=YELLOW),label('U',center+LEFT*2,size=29,color=BLUE),label('V',center+RIGHT*2,size=29,color=GOLD))
        group_mark=path([center+[-1.55,-.71,0],center+[-1.75,-.71,0],center+[-1.75,-1.89,0],center+[-1.55,-1.89,0]],TEAL,1.5)
        points=VGroup(*[Dot(point,color=WHITE,radius=.045) for point in [a,ap,b]])
        self.play(FadeIn(strips),Create(patches),FadeIn(labels),Create(group_mark),FadeIn(points),run_time=1.5)
        self.statement('X = U ∪ V, with U and V open\nU ∩ V = A ∪ B\nA, B disjoint, nonempty, open\n\nα: a → b in U; β: b → a in V\na ∈ A; b ∈ B; f = α ∗ β',size=26,hold=3)
        fa=self.trace(alpha,BLUE,2);fb=self.trace(beta,GOLD,2)
        flabels=VGroup(label('α',center+[-1.9,.7,0],size=27,color=BLUE),label('β',center+[1.9,.7,0],size=27,color=GOLD))
        self.play(FadeIn(flabels),run_time=.7)
        caption=label('A is the union of the two lower overlap pieces.',center+DOWN*2.6,size=21,width=5.9,color=GREY)
        self.play(FadeIn(caption),run_time=.7);self.wait(3);self.still('20d_overlap_hypotheses')
        self.statement('(a) ⟨[f]⟩ is infinite cyclic.\n\n[f]<sup>m</sup> ≠ e for every integer m ≠ 0.\n\nNo nonzero repetition of f\ncontracts to the constant loop.',size=28,hold=3)
        traveler=Dot(a,color=YELLOW)
        self.play(FadeIn(traveler),run_time=.6)
        self.play(MoveAlongPath(traveler,path(np.vstack([alpha,beta]),BLUE)),run_time=3,rate_func=linear)
        self.play(FadeOut(traveler),run_time=.6);self.wait(3);self.still('20b_overlap_a')
        self.statement("γ: a → a' in U; δ: a' → a in V\na' ∈ A; g = γ ∗ δ\n\n(c) ⟨[f]⟩ ∩ ⟨[g]⟩ = {e}\n\nA common power can only be e.\nThis does not assert [g] = e.",size=27,hold=3)
        self.play(fa.animate.set_stroke(opacity=.3),fb.animate.set_stroke(opacity=.3),run_time=.7)
        self.trace(gamma,BLUE,1.5);self.trace(delta,GOLD,1.5)
        self.play(FadeIn(label('γ',a+[-.9,.6,0],size=24,color=BLUE)),FadeIn(label('δ',a+[.9,.6,0],size=24,color=GOLD)),run_time=.7)
        self.wait(3);self.still('20c_overlap_c')


class ArcNonseparation(TalkScene):
    def construct(self):
        self.cue('The path existence result used in both steps',hold=.5)
        center=LEFT*3.2
        arc=path(curve_points(.35,TAU-.35)*.8+center,BLUE,5)
        self.play(Create(arc),run_time=1.2)
        self.statement('An arc D is homeomorphic to [0, 1].\n\nTheorem 63.2: S² − D is connected.\n\nIt is open and locally path connected;\ntherefore it is path connected.',size=27,hold=2)
        self.cite('Munkres, Theorem 63.2, p. 389; §25 for local path connectedness')
        self.trace([center+[-.7,-.3,0],center+[.4,.15,0],center+[2.3,0,0]],YELLOW,2)
        self.wait(3);self.still('17_arc_nonseparation')


class TwoArcs(TalkScene):
    def construct(self):
        self.cue('Step 1: S² − C has precisely two components',hold=1)
        center=LEFT*3.1;scale=.9
        sphere=sphere_mesh(center,2)
        t0,t1=.3,3.45
        pc1=curve_points(t0,t1)*scale+center
        pc2=curve_points(t1,t0+TAU)*scale+center
        sc1=center+2*project3(inverse_stereographic(curve_points(t0,t1)/2))
        sc2=center+2*project3(inverse_stereographic(curve_points(t1,t0+TAU)/2))
        c1=path(sc1,BLUE,5);c2=path(sc2,GOLD,5)
        self.play(FadeIn(sphere),Create(c1),Create(c2),run_time=1.8)
        self.statement('C = C₁ ∪ C₂\nC₁ ∩ C₂ = {p, q}\n\nC₁ and C₂ are arcs.',size=32,hold=2.4)
        self.cue('Use a planar chart with its omitted point outside C.',hold=1.2)
        self.play(FadeOut(sphere),Transform(c1,path(pc1,BLUE,5)),Transform(c2,path(pc2,GOLD,5)),run_time=1.8)
        self.play(FadeIn(VGroup(chart_tag(),label('C₁',center+[-.8,1.9,0],size=27,color=BLUE),label('C₂',center+[1,-2.1,0],size=27,color=GOLD))),run_time=.8)
        for t,name,offset in [(t0,'p',[.25,.28,0]),(t1,'q',[-.25,-.3,0])]:
            v=curve_point(t)*scale+center
            self.play(FadeIn(omitted(v)),FadeIn(label(name,v+offset,size=26)),run_time=.7)
        self.clear_statement()
        self.cite('Munkres: arc complements 63.2; separation 61.3; proof setup 63.4')
        self.cue('Set X = S² − p − q',hold=.8)
        fact1=label('U = S² − C₁;  V = S² − C₂\nU and V are open in X.',[3.4,1.8,0],size=28,width=5.7)
        self.play(FadeIn(fact1),run_time=1);self.wait(2.4)
        fact2=label('U ∩ V = S² − C\nAt least two components (61.3).',[3.4,.2,0],size=28,width=5.7)
        self.play(FadeIn(fact2),run_time=1);self.wait(2.4)
        self.still('18_intersection')
        fact3=label('X = U ∪ V\n= S² − p − q',[3.4,-1.4,0],size=29,color=YELLOW,width=5.7)
        self.play(FadeIn(fact3),run_time=1);self.wait(3.0)
        self.still('19_union')
        self.cue('Suppose U ∩ V has more than two components',hold=1.8)
        self.still('19a_combined_facts')


class NoThirdComponent(TalkScene):
    def construct(self):
        self.cue('Step 1: suppose there are more than two components',hold=1)
        self.cite('Munkres, Theorem 63.4, Step 1, p. 391; §25 for local connectedness')
        self.statement("A₁ and A₂: two components of U ∩ V\nB: the union of all the others\n\nS² − C is locally connected,\nso A₁, A₂ and B are open.\n\na ∈ A₁;  a' ∈ A₂;  b ∈ B",pos=ORIGIN,width=11.5,size=30,hold=6)
        self.still('20_three_components')
        self.clear_statement()
        center=LEFT*3.4
        # Keep the original 30 degree elevation; orbit sideways toward the lower loop.
        azimuth=-75*DEGREES
        right=np.array([np.cos(azimuth),np.sin(azimuth),0])
        up=np.array([-.5*np.sin(azimuth),.5*np.cos(azimuth),np.sqrt(3)/2])
        view=np.column_stack([right,up,np.zeros(3)])
        project=lambda pts:np.asarray(pts) @ view
        sphere=sphere_mesh(center,2.15,project=project)
        self.play(FadeIn(sphere),run_time=2)
        schematic=label('Hypothetical path arrangement on S²',[-3.4,-3.1,0],size=22,width=5.3,color=GREY)
        self.play(FadeIn(schematic),run_time=1)
        lift=lambda pts:center+2.15*project(inverse_stereographic(np.array(pts)))
        a,ap,b=lift([[-1,0,0],[0,0,0],[1,0,0]])
        dots=VGroup(*[Dot(v,color=WHITE,radius=.065) for v in [a,ap,b]])
        names=VGroup(label('a',a+[-.24,.32,0],size=25),label("a'",ap+[.34,.04,0],size=25),label('b',b+[.24,.32,0],size=25))
        self.play(FadeIn(dots),FadeIn(names),run_time=1)
        def route(x0,x1,height):
            t=np.linspace(0,1,121)
            return lift(np.column_stack([x0+(x1-x0)*t,height*np.sin(PI*t),np.zeros(len(t))]))
        alpha=route(-1,1,.95);beta=route(1,-1,-.95)
        gamma=route(-1,0,.5);delta=route(0,-1,-.5)

        component_labels=VGroup(label('A₁',a+[-.15,-.5,0],size=26,color=TEAL),label('A₂',ap+[.72,-.55,0],size=26,color=TEAL),label('B',b+[.05,-.5,0],size=26,color=YELLOW))
        self.play(FadeIn(component_labels),run_time=1)
        self.cite('Paths: Theorem 63.2     Munkres, Theorem 63.4, Step 1, p. 391')
        leg=label('Blue: in U     Gold: in V',[-3.4,2.45,0],size=23,width=5.3)
        self.play(FadeIn(leg),run_time=.7)
        def named_path(points, symbol, position, color, index=60):
            name=label(symbol,position,size=31,color=color)
            anchor=points[index]
            offset=np.asarray(position)-anchor
            direction=offset/np.linalg.norm(offset)
            leader=Line(anchor+direction*.12,np.asarray(position)-direction*.22,color=color,stroke_width=1)
            self.play(FadeIn(name),Create(leader),run_time=.5)
            curve=self.trace(points,color,3)
            tangent=points[index+3]-points[index-3]
            tangent/=np.linalg.norm(tangent)
            normal=np.array([-tangent[1],tangent[0],0])
            arrow=path([anchor+tangent*.13,anchor-tangent*.1+normal*.075,anchor-tangent*.1-normal*.075],color,1,True).set_fill(color,1)
            self.play(FadeIn(arrow),run_time=.5)
            return VGroup(curve,name,leader,arrow)
        def path_opacity(group, opacity):
            # Changing only the curve stroke keeps an open path unfilled.
            return [group[0].animate.set_stroke(opacity=opacity),*[part.animate.set_opacity(opacity) for part in group[1:]]]
        self.statement('U = S² − C₁ is path connected.\n\nChoose α: a → b in U.',size=29,hold=1)
        fa=named_path(alpha,'α',[-5.98,.35,0],BLUE)
        self.statement('V = S² − C₂ is path connected.\n\nChoose β: b → a in V.',size=29,hold=1)
        fb=named_path(beta,'β',[-.8,-.35,0],GOLD)
        self.statement('α: a → b in U\nβ: b → a in V\n\nf = α ∗ β\nPath multiplication: α, then β.',size=29,hold=1)
        traveler=Dot(a,color=YELLOW,radius=.075)
        self.play(FadeIn(traveler),run_time=.4)
        self.play(MoveAlongPath(traveler,fa[0]),run_time=1.5,rate_func=linear)
        self.play(MoveAlongPath(traveler,fb[0]),run_time=1.5,rate_func=linear)
        self.play(FadeOut(traveler),run_time=.4)
        self.wait(3);self.still('20_paths_f')
        self.play(*path_opacity(fa,.25),*path_opacity(fb,.25),run_time=.7)
        self.statement("Choose γ: a → a' in U.\n\nAgain use path connectedness of U.",size=29,hold=1)
        ga=named_path(gamma,'γ',[-5.75,-1.85,0],BLUE,index=75)
        self.statement("Choose δ: a' → a in V.\n\nAgain use path connectedness of V.",size=29,hold=1)
        gb=named_path(delta,'δ',[-1.65,-2.15,0],GOLD,index=45)
        self.statement("γ: a → a' in U\nδ: a' → a in V\n\ng = γ ∗ δ\nPath multiplication: γ, then δ.",size=29,hold=1)
        self.play(FadeIn(traveler),run_time=.4)
        self.play(MoveAlongPath(traveler,ga[0]),run_time=1.5,rate_func=linear)
        self.play(MoveAlongPath(traveler,gb[0]),run_time=1.5,rate_func=linear)
        self.play(FadeOut(traveler),run_time=.4)
        self.wait(3);self.still('20_paths_g')
        self.cite('Munkres, Theorem 63.1(a),(c), p. 385; Theorem 63.4, Step 1, p. 391')
        self.statement('U ∩ V = (A₁ ∪ A₂) ∪ B\n\nTheorem 63.1(a):\n[f] ≠ e in π₁(X, a)',size=30,hold=5)
        self.play(*path_opacity(fa,1),*path_opacity(fb,1),*path_opacity(ga,.25),*path_opacity(gb,.25),run_time=1.5)
        self.wait(3);self.still('21_nontrivial_f')
        self.statement('U ∩ V = A₁ ∪ (A₂ ∪ B)\n\nTheorem 63.1(a), applied to g:\n[g] ≠ e in π₁(X, a)',size=29,hold=5)
        self.play(*path_opacity(ga,1),*path_opacity(gb,1),*path_opacity(fa,.25),*path_opacity(fb,.25),run_time=1.5)
        self.wait(3);self.still('21_nontrivial_g')
        self.clear_statement()
        self.play(*[FadeOut(m) for m in [sphere,schematic,dots,names,fa,fb,ga,gb,leg,component_labels]],run_time=1.5)
        self.cue('π₁(X, a) is infinite cyclic',hold=1)
        self.statement('Since π₁(X, a) is infinite cyclic,\n\n[f]<sup>m</sup> = [g]<sup>k</sup>\n\nfor some nonzero integers m and k.\nThis common element is not the identity.',pos=ORIGIN,width=11.5,size=32,hold=6)
        self.still('22_common_powers')
        self.statement('But 63.1(c), using (A₁ ∪ A₂) and B, gives\n\n⟨[f]⟩ ∩ ⟨[g]⟩ = {e}.\n\nThe common nonidentity power contradicts this.',pos=ORIGIN,width=11.5,size=31,hold=6)
        self.still('22_integer_contradiction')
        self.cue('Step 1 is complete',hold=1)
        self.statement('At least two components by 61.3.\nMore than two leads to a contradiction.\n\nS² − C has precisely two components W₁ and W₂.',pos=ORIGIN,width=11.5,size=31,hold=5)
        self.still('22a_exactly_two')


class CommonBoundary(TalkScene):
    def construct(self):
        self.cue('Exactly two is proved. Now show bd W₁ = C = bd W₂.',hold=1)
        shift=LEFT*3.2+DOWN*.45;scale=.85
        angle=PI/2-.65
        rotation=np.array([[np.cos(angle),np.sin(angle),0],[-np.sin(angle),np.cos(angle),0],[0,0,1]])
        place=lambda pts:np.asarray(pts) @ rotation*scale+shift
        pts=place(curve_points())
        fill=path(pts,TEAL,0,True).set_fill(TEAL,.12)
        outline=path(pts,BLUE,4)
        self.play(FadeIn(fill),Create(outline),run_time=2)
        self.play(FadeIn(VGroup(chart_tag(),label('W₁',[-3.5,-1.5,0],color=TEAL),label('W₂',[-5.2,.8,0],color=GOLD))),run_time=.8)
        self.cite('MATH409 Homework 3, Problem 1(c)     Munkres 63.4, Step 2')
        self.statement('Homework 3, Problem 1(c)\nU open ⇔ bd U = Ū − U.\n\nW₁ and W₂ are open, so\nbd Wᵢ = W̄ᵢ − Wᵢ.\n\nEvery point off C has a\nneighborhood in one component.',size=27,hold=7)
        self.still('22b_boundary_homework')
        balls=VGroup(neighborhood(np.array([-3.4,.1,0]),.28,TEAL),neighborhood(np.array([-5.3,-.6,0]),.28,GOLD))
        self.play(Create(balls),run_time=1.5)
        self.statement('Thus neither boundary\ncontains a point off C.\n\nbd W₁ ⊂ C;  bd W₂ ⊂ C',size=30,hold=6)
        self.play(FadeOut(balls),run_time=.8)
        self.cite(CITATIONS['CommonBoundary'])
        self.cue('Fix x ∈ C and an open neighborhood U of x.',hold=2)
        d=boundary_example(.24,.7);x=place(d['x'])
        nb=neighborhood(x,.7*scale)
        short=path(place(d['short']),BLUE,7);long=path(place(d['long']),GOLD,4)
        xl=label('x',x+[.15,-.38,0],size=26)
        ul=label('U',x+[.75,.45,0],size=27)
        self.play(Create(nb),FadeIn(Dot(x,color=WHITE)),FadeIn(xl),FadeIn(ul),run_time=1.5)
        self.play(Create(long),Create(short),FadeOut(outline),run_time=2)
        self.play(FadeIn(VGroup(label('C₁',x+[.7,.25,0],size=25,color=BLUE),label('C₂',[-4.8,-1.8,0],size=25,color=GOLD))),run_time=.8)
        self.statement('Choose a short arc C₁ ⊂ U\nwith x in its relative interior.\nC₂ is the remaining arc.\n\nC = C₁ ∪ C₂',size=28,hold=6)
        self.still('23_short_arc')
        self.statement('S² − C₂ is path connected.\n\nChoose a path from W₁ to W₂\nthat avoids C₂.\n\nAny crossing of C must then\nlie in C₁, hence in U.',size=27,hold=6)
        endpoints=VGroup(Dot(place(d['a']),color=WHITE),Dot(place(d['b']),color=WHITE),label('a',place(d['a'])+[-.4,-.3,0],size=25),label('b',place(d['b'])+[-.4,.15,0],size=25))
        self.play(FadeIn(endpoints),run_time=.7)
        route=self.trace(place(d['route']),WHITE,7)
        y=place(d['y'])
        cross=Dot(y,radius=.085,color=YELLOW).set_stroke(BG,width=2)
        yl=label('y',y+[-.45,-.5,0],size=29,color=YELLOW)
        leader=Line(y+[-.06,-.06,0],y+[-.3,-.34,0],color=YELLOW,stroke_width=1)
        self.play(FadeIn(cross),FadeIn(yl),Create(leader),run_time=1)
        self.statement('At an exit from W₁,\ny ∈ bd W₁.\n\nThe path avoids C₂, so\ny ∈ bd W₁ ∩ C₁ ⊂ U.\n\ny need not equal x.',size=29,hold=7)
        self.still('24_boundary_crossing')
        self.play(FadeOut(route),FadeOut(cross),FadeOut(yl),FadeOut(leader),FadeOut(endpoints),run_time=1)
        for span,rad in [(.14,.43),(.08,.26)]:
            d=boundary_example(span,rad)
            self.play(Transform(nb,neighborhood(x,rad*scale)),Transform(short,path(place(d['short']),BLUE,7)),Transform(long,path(place(d['long']),GOLD,4)),run_time=2)
            route=self.trace(place(d['route']),WHITE,4)
            dot=Dot(place(d['y']),color=YELLOW,radius=.075)
            self.play(FadeIn(dot),run_time=.7);self.wait(2)
            self.play(FadeOut(route),FadeOut(dot),run_time=.7)
        self.cite('HW3 boundary definition; Munkres §17 closure criterion; Thm. 63.4, pp. 391–392')
        self.statement('HW3 boundary definition:\nbd A = Ā ∩ closure(S² − A).\nThus bd A is closed.\n\nEvery open U containing x has\nU ∩ bd W₁ ≠ ∅.\nSo x ∈ closure(bd W₁) = bd W₁.',size=27,hold=8)
        self.still('25_closed_boundary')
        self.cue('Repeat with W₁ and W₂ exchanged.',hold=2)
        self.statement('bd W₁ = C = bd W₂\n\nExactly two components,\nwith all of C as their\ncommon boundary.',size=32,hold=7)
        self.still('26_common_boundary')


class WindingApplication(TalkScene):
    def construct(self):
        self.cite('Planar form: Munkres, Theorem 63.4, p. 390')
        self.cue('From the sphere to the plane',hold=1)
        planar=label('For C ⊂ ℝ², the two complementary components\nare one bounded region and one unbounded region.\n\nWe now call them inside and outside.',ORIGIN,size=34,width=12)
        self.play(FadeIn(planar),run_time=1);self.wait(3)
        self.still('26a_planar_regions')
        self.play(FadeOut(planar),run_time=.8)
        self.cite(CITATIONS['WindingApplication'])
        self.cue('Winding number and applications',hold=1)
        self.statement('f traces C once; q ∉ C.\n\nd<sub>q</sub>(t) = (f(t) − q)/‖f(t) − q‖\n\nThe winding number n(f, q)\nis the integer represented by\nthe loop d<sub>q</sub> in S¹.',size=27,hold=3)
        shift=LEFT*3.5;pts=curve_points()*.8+shift
        c=path(pts,BLUE,4)
        dial_center=np.array([-.6,-1.65,0]);dial=Circle(radius=.65,color=GREY).move_to(dial_center)
        self.play(Create(c),Create(dial),run_time=2)
        for observer,name,target_count in [(CENTER*.8+shift,'q inside',1),(np.array([-1.2,.5,0]),'q outside',0)]:
            q=Dot(observer,color=GOLD);ql=label('q',observer+[-.18,-.25,0],size=24,color=GOLD)
            t=ValueTracker(0)
            point=lambda:curve_point(t.get_value())*.8+shift
            direction=lambda:(point()-observer)/np.linalg.norm(point()-observer)
            traveler=always_redraw(lambda:Dot(point(),color=YELLOW,radius=.06))
            ray=always_redraw(lambda:Line(observer,point(),color=YELLOW,stroke_width=1.8))
            needle=always_redraw(lambda:Arrow(dial_center,dial_center+direction()*.58,buff=0,color=YELLOW,stroke_width=2))
            self.play(FadeIn(q),FadeIn(ql),FadeIn(traveler),FadeIn(ray),FadeIn(needle),run_time=1.1)
            if target_count==0:
                self.statement('For an oriented simple closed C:\n\nn(f, q) = 0 outside,\nn(f, q) = +1 or −1 inside.\n\nReversing orientation\nchanges the sign.',size=29,hold=4)
            self.play(t.animate.set_value(TAU),run_time=5,rate_func=linear)
            result=label(f'{name}: n(f, q) = {target_count}',[-3.4,-2.7,0],size=26,width=5.5,color=YELLOW)
            self.play(FadeIn(result),run_time=.8);self.wait(2)
            self.still('27_winding_inside' if target_count else '28_winding_outside')
            self.play(*[FadeOut(m) for m in [q,ql,traveler,ray,needle,result]],run_time=.8)
        self.statement('Theorem 65.2\np, q in different components:\ninclusion C → S² − {p, q}\ninduces a π₁ isomorphism.\n\nThe winding result uses\nfurther arguments after §63.',size=27,hold=5)
        self.still('28a_winding_theorem')
        self.play(FadeOut(dial),run_time=.7)
        self.cite('Graphics: W3C SVG 2, §13.4.2     Motion planning: LaValle, Planning Algorithms, §6.2')
        self.cue('Applications to planar models',hold=1)
        fill=path(pts,TEAL,0,True).set_fill(TEAL,.23)
        self.play(FadeIn(fill),run_time=1.5)
        self.statement('Graphics: winding determines\nwhich points receive a fill.\n\nFor a simple closed boundary,\nnonzero winding selects\nthe bounded component.',size=28,hold=3)
        self.still('29_application')
        self.statement('Motion planning: model an\nobstacle by a simple polygon.\n\nA path from outside to inside\nmust meet its boundary.\nA point robot must stay outside.',size=27,hold=3)
        robot=Dot(shift+[-1.9,-1.8,0],color=YELLOW,radius=.1)
        route=path([shift+[-1.9,-1.8,0],shift+[-2,-.7,0],shift+[-1.8,1.9,0],shift+[1.6,2,0],shift+[2,1.5,0]],YELLOW,2)
        self.play(FadeIn(robot),run_time=.8);self.play(Create(route),MoveAlongPath(robot,route),run_time=4)
        self.still('29a_motion_planning')



class ComplexAnalysis(TalkScene):
    def construct(self):
        self.cue('Application 1: complex analysis',hold=1)
        center=LEFT*3.3;pts=curve_points()*.8+center
        curve=path(pts,BLUE,4)
        fill=path(pts,TEAL,0,True).set_fill(TEAL,.12)
        q=center+[-.3,-.25,0];outside=center+[2.05,-.5,0]
        self.play(Create(curve),FadeIn(fill),run_time=1.6)
        self.play(FadeIn(VGroup(Dot(q,color=YELLOW),label('q',q+DOWN*.3,size=26),label('n(C, q): winding number',center+UP*2.25,size=25,width=5.7),label('n(C, q) = 1',center+DOWN*2.25,size=26,color=TEAL),Dot(outside,color=GOLD),label('0',outside+DOWN*.35,size=26,color=GOLD))),run_time=.8)
        self.statement('For a positively oriented,\npiecewise smooth Jordan curve C:\nn(C, q) = 1 inside, 0 outside.\n\nIf F is holomorphic on a neighborhood\nof C and its interior, and q is inside,\n\n∮<sub>C</sub> F(z)/(z − q) dz = 2πi F(q).',size=25,hold=3)
        point=Dot(pts[0],color=YELLOW,radius=.065)
        self.play(FadeIn(point),run_time=.6);self.play(MoveAlongPath(point,curve),run_time=5,rate_func=linear)
        self.play(FadeOut(point),run_time=.6)
        self.wait(3);self.still('29_complex_analysis')


class GraphicsApplication(TalkScene):
    def construct(self):
        self.cue('Application 2: computational geometry and graphics',hold=1)
        center=LEFT*3.4
        pts=np.array([[-1.6,-1.1,0],[.9,-1.5,0],[1.7,.4,0],[.6,1.5,0],[-1.5,.9,0]])+center
        boundary=path(pts,BLUE,4,True)
        self.play(Create(boundary),run_time=1.3)
        q=center;hit=center+[1.7-(.4/1.9)*.8,0,0]
        self.play(FadeIn(Dot(q,color=YELLOW)),FadeIn(label('q',q+DOWN*.3,size=25)),Create(Line(q,center+[2.5,0,0],color=YELLOW,stroke_width=2)),run_time=1)
        self.play(FadeIn(Dot(hit,color=GOLD)),run_time=.7)
        self.statement('For a simple polygon and q off its boundary:\n\nA transverse ray avoiding vertices\nhas an odd number of crossings inside,\nand an even number outside.\n\nThe nonzero winding fill rule\nselects the interior.',size=26,hold=3)
        fill=path(pts,TEAL,0,True).set_fill(TEAL,.25)
        self.play(FadeIn(fill),run_time=1.5)
        self.play(FadeIn(label('1 crossing: inside',center+DOWN*2.2,size=27,color=TEAL)),run_time=.8)
        self.wait(3);self.still('29_graphics')


class RoboticsApplication(TalkScene):
    def construct(self):
        self.cue('Application 3: planar motion planning',hold=1)
        center=LEFT*3.3
        pts=np.array([[-1.25,-1.1,0],[1.25,-1.1,0],[1.25,1.1,0],[-1.25,1.1,0]])+center
        obstacle=path(pts,BLUE,4,True).set_fill(TEAL,.18)
        self.play(Create(obstacle),run_time=1.2)
        self.statement('Model a point robot in ℝ².\nAn obstacle is a simple polygon\ntogether with its interior.\n\nEvery continuous path from the\nexterior to the interior meets\nthe polygon boundary.',size=27,hold=2)
        start=center+[-2,-1.7,0];finish=center+[2,1.7,0]
        blocked=path([start,center],RED,3)
        self.play(Create(blocked),run_time=1.3)
        self.play(FadeIn(label('Crosses the boundary',center+DOWN*2.3,size=24,color=RED)),run_time=.7)
        route=path([start,center+[-2,1.7,0],finish],YELLOW,3)
        robot=Dot(start,color=YELLOW,radius=.09)
        self.play(FadeIn(robot),run_time=.6)
        self.play(Create(route),MoveAlongPath(robot,route),run_time=4,rate_func=linear)
        self.wait(3);self.still('29_robotics')


class SegmentationApplication(TalkScene):
    def construct(self):
        self.cue('Application 4: image segmentation',hold=1)
        center=LEFT*3.3;pts=curve_points()*.78+center
        picture=Rectangle(width=4.5,height=4,stroke_color=GREY,stroke_width=1,fill_color='#222222',fill_opacity=1).move_to(center)
        object_shape=path(pts,'#999999',0,True).set_fill('#999999',1)
        self.play(FadeIn(picture),FadeIn(object_shape),run_time=1.3)
        contour=path(pts,BLUE,4,True)
        self.play(Create(contour),run_time=2)
        self.statement('When a detected contour C is\na simple closed curve, it separates\nthe object region from the background.\n\nMask M(q) = 1 inside C,\nM(q) = 0 outside C.\n\nFinding C requires an image model.',size=27,hold=3)
        self.play(object_shape.animate.set_fill(TEAL,.7),run_time=1.5)
        self.play(FadeIn(VGroup(label('1',center,size=35),label('0',center+[1.8,1.5,0],size=35))),run_time=.7)
        self.play(FadeIn(label('Illustrative contour and mask',center+DOWN*2.4,size=23,color=GREY)),run_time=.7)
        self.wait(3);self.still('29_segmentation')


class Closing(TalkScene):
    def construct(self):
        self.remove(self.source_line)
        self.cue('References and animation credit',hold=.5)
        entries=[
            ('Topology','Munkres · Topology, 2nd ed.\n§§52–54, 58–59, 61, 63, 65'),
            ('Applications','NIST DLMF · §1.9(iii); W3C · SVG 2\nLaValle · Planning Algorithms, §6.2\nChan, Sandberg and Vese (2000)'),
            ('Software','The Manim Community Developers\nManim v0.22.1 · manim.community\ngithub.com/ManimCommunity/manim'),
            ('Animations','Bilol Abdilxayev · math-animations\ngithub.com/x2lol/math-animations'),
        ]
        allrows=VGroup()
        for i,(head,body) in enumerate(entries):
            col=i//2;row=i%2;x=-3.45 if col==0 else 3.45;y=1.8-row*2.6
            allrows.add(label(head,[x,y,0],size=27,color=BLUE,width=6),label(body,[x,y-.85,0],size=21,width=6))
        self.play(FadeIn(allrows),run_time=1.5);self.wait(3);self.still('30_closing')
