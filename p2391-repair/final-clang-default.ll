; ModuleID = '/workspace/scratch/p2391/repair/final/v-before/emit.c'
source_filename = "/workspace/scratch/p2391/repair/final/v-before/emit.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-unknown-linux-gnu"

@.str = private unnamed_addr constant [27 x i8] c"NewLang: assertion failed\0A\00", align 1
@stderr = external local_unnamed_addr global ptr, align 8
@nl_allocate_one = internal global ptr @malloc, align 8
@nl_release_one = internal global ptr @free, align 8

; Function Attrs: nounwind uwtable
define dso_local noundef i32 @main() local_unnamed_addr #0 {
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 1, i24 67587)
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 2, i24 67587)
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 0, i24 139054)
  ret i32 0
}

; Function Attrs: nounwind uwtable
define internal fastcc void @nl_fn_14(i8 noundef zeroext range(i8 0, 3) %0, i24 range(i24 67587, 139055) %1) unnamed_addr #0 {
  %3 = lshr i24 %1, 8
  %4 = lshr i24 %1, 16
  %5 = load volatile ptr, ptr @nl_allocate_one, align 8, !tbaa !9
  %6 = tail call ptr %5(i64 noundef 1) #5, !inline_history !11
  %7 = icmp eq ptr %6, null
  br i1 %7, label %25, label %8

8:                                                ; preds = %2
  store i8 46, ptr %6, align 1, !tbaa !12
  %9 = load volatile ptr, ptr @nl_allocate_one, align 8, !tbaa !9
  %10 = tail call ptr %9(i64 noundef 2) #5, !inline_history !11
  %11 = icmp eq ptr %10, null
  br i1 %11, label %12, label %14

12:                                               ; preds = %8
  %13 = load volatile ptr, ptr @nl_release_one, align 8, !tbaa !9
  tail call void %13(ptr noundef nonnull %6) #5, !inline_history !11
  br label %25

14:                                               ; preds = %8
  store i8 31, ptr %10, align 1, !tbaa !12
  %15 = getelementptr inbounds nuw i8, ptr %10, i64 1
  store i8 2, ptr %15, align 1, !tbaa !12
  %16 = load i8, ptr %6, align 1, !tbaa !12
  %17 = load i16, ptr %10, align 1
  %18 = load volatile ptr, ptr @nl_release_one, align 8, !tbaa !9
  tail call void %18(ptr noundef nonnull %10) #5, !inline_history !11
  %19 = load volatile ptr, ptr @nl_release_one, align 8, !tbaa !9
  tail call void %19(ptr noundef nonnull %6) #5, !inline_history !11
  %20 = zext i8 %16 to i32
  %21 = shl nuw nsw i32 %20, 8
  %22 = zext i16 %17 to i32
  %23 = shl nuw i32 %22, 16
  %24 = or disjoint i32 %23, %21
  br label %25

25:                                               ; preds = %2, %12, %14
  %26 = phi i32 [ %24, %14 ], [ 17302273, %2 ], [ 17302274, %12 ]
  %27 = lshr i32 %26, 16
  %28 = lshr i32 %26, 24
  %29 = trunc i32 %26 to i8
  %30 = icmp eq i8 %0, %29
  br i1 %30, label %34, label %31

31:                                               ; preds = %25
  %32 = load ptr, ptr @stderr, align 8, !tbaa !13
  %33 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %32) #6
  tail call void @abort() #7
  unreachable

34:                                               ; preds = %25
  %35 = lshr i32 %26, 8
  %36 = and i32 %35, 255
  %37 = and i24 %1, 255
  %38 = zext nneg i24 %37 to i32
  %39 = icmp eq i32 %36, %38
  br i1 %39, label %43, label %40

40:                                               ; preds = %34
  %41 = load ptr, ptr @stderr, align 8, !tbaa !13
  %42 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %41) #6
  tail call void @abort() #7
  unreachable

43:                                               ; preds = %34
  %44 = and i32 %27, 255
  %45 = and i24 %3, 255
  %46 = zext nneg i24 %45 to i32
  %47 = icmp eq i32 %44, %46
  br i1 %47, label %51, label %48

48:                                               ; preds = %43
  %49 = load ptr, ptr @stderr, align 8, !tbaa !13
  %50 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %49) #6
  tail call void @abort() #7
  unreachable

51:                                               ; preds = %43
  %52 = zext nneg i24 %4 to i32
  %53 = icmp eq i32 %28, %52
  br i1 %53, label %57, label %54

54:                                               ; preds = %51
  %55 = load ptr, ptr @stderr, align 8, !tbaa !13
  %56 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %55) #6
  tail call void @abort() #7
  unreachable

57:                                               ; preds = %51
  ret void
}

; Function Attrs: cold nofree noreturn nounwind
declare void @abort() local_unnamed_addr #1

; Function Attrs: mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite, errnomem: write)
declare noalias noundef ptr @malloc(i64 noundef) #2

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)
declare void @free(ptr allocptr noundef captures(none)) #3

; Function Attrs: nofree nounwind
declare noundef i64 @fwrite(ptr noundef readonly captures(none), i64 noundef, i64 noundef, ptr noundef captures(none)) local_unnamed_addr #4

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { cold nofree noreturn nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite, errnomem: write) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #4 = { nofree nounwind }
attributes #5 = { nounwind }
attributes #6 = { cold }
attributes #7 = { cold noreturn nounwind }

!llvm.module.flags = !{!0, !1, !2}
!llvm.ident = !{!3}
!llvm.errno.tbaa = !{!4}

!0 = !{i32 8, !"PIC Level", i32 2}
!1 = !{i32 7, !"PIE Level", i32 2}
!2 = !{i32 7, !"uwtable", i32 2}
!3 = !{!"clang version 23.1.3 (https://github.com/llvm/llvm-project 0d261d1ca552c95a8f007e061c787ac7132fbcbc)"}
!4 = !{!5, !6, i64 0}
!5 = !{!"__libc_errno", !6, i64 0}
!6 = !{!"int", !7, i64 0}
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = !{!10, !10, i64 0}
!10 = !{!"any pointer", !7, i64 0}
!11 = distinct !{null, null}
!12 = !{!7, !7, i64 0}
!13 = !{!14, !14, i64 0}
!14 = !{!"p1 _ZTS8_IO_FILE", !10, i64 0}
